"""
Celery tasks for transcription workflow.
"""
import os
import logging
from celery import Task
from app.core.celery_app import celery_app
from app.core.redis import get_redis_client
from app.services.platform_detector import PlatformDetector
from app.services.video_downloader import VideoDownloader, VideoDownloadError
from app.services.transcription import TranscriptionService, TranscriptionError
from app.services.cleanup import CleanupService
from app.models.schemas import LanguageEnum, JobStatusEnum

logger = logging.getLogger(__name__)


class TranscriptionTask(Task):
    """Custom task class with shared resources."""

    def __init__(self):
        super().__init__()
        self._downloader = None
        self._transcriber = None
        self._redis = None

    @property
    def downloader(self):
        if self._downloader is None:
            self._downloader = VideoDownloader()
        return self._downloader

    @property
    def transcriber(self):
        if self._transcriber is None:
            self._transcriber = TranscriptionService()
        return self._transcriber

    @property
    def redis(self):
        if self._redis is None:
            self._redis = get_redis_client()
        return self._redis


@celery_app.task(bind=True, base=TranscriptionTask, name='app.tasks.transcription.transcribe_video')
def transcribe_video(
    self,
    job_id: str,
    url: str,
    language: str = 'auto',
    include_timestamps: bool = False
) -> dict:
    """
    Celery task to transcribe video from URL.

    Args:
        job_id: Unique job identifier
        url: Video URL
        language: Language code (auto, en, th)
        include_timestamps: Whether to include timestamps

    Returns:
        Dict containing transcription result
    """
    redis_client = self.redis

    try:
        # Update job status: Starting
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.PROCESSING,
            progress=5,
            message="Validating URL..."
        )

        # Validate platform
        platform = PlatformDetector.detect_platform(url)
        if not PlatformDetector.is_valid_url(url):
            raise ValueError(f"Unsupported URL or platform: {url}")

        platform_name = PlatformDetector.get_platform_name(platform)

        # Update job status: Downloading
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.PROCESSING,
            progress=10,
            message=f"Downloading from {platform_name}..."
        )

        # Download and extract audio
        try:
            download_result = self.downloader.download_audio(url)
            audio_path = download_result['audio_path']
            duration = download_result['duration']
            title = download_result['title']
            file_id = download_result['file_id']
        except VideoDownloadError as e:
            raise Exception(f"Download failed: {str(e)}")

        # Update job status: Download complete
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.PROCESSING,
            progress=40,
            message="Download complete, preparing audio..."
        )

        # Update job status: Transcribing
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.PROCESSING,
            progress=50,
            message="Transcribing audio with Whisper AI..."
        )

        # Transcribe audio
        try:
            language_enum = LanguageEnum(language)
            transcription_result = self.transcriber.transcribe_with_fallback(
                audio_path,
                preferred_language=language_enum,
                include_timestamps=include_timestamps
            )
            transcription_text = transcription_result['text']
            detected_language = transcription_result.get('detected_language')
        except TranscriptionError as e:
            # Clean up audio file before raising
            CleanupService.delete_file(audio_path)
            raise Exception(f"Transcription failed: {str(e)}")

        # Update job status: Transcription complete
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.PROCESSING,
            progress=85,
            message="Transcription complete, saving result..."
        )

        # Update job status: Completing
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.PROCESSING,
            progress=95,
            message="Finalizing..."
        )

        # Store result in Redis
        result = {
            'job_id': job_id,
            'status': JobStatusEnum.COMPLETED.value,
            'transcription': transcription_text,
            'detected_language': detected_language or language,
            'duration': duration,
            'platform': platform.value,
            'title': title,
        }

        # Store result in Redis (expires after 1 hour)
        store_job_result(redis_client, job_id, result)

        # Update final job status
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.COMPLETED,
            progress=100,
            message="Transcription completed successfully"
        )

        # Clean up temporary audio file
        CleanupService.delete_file(audio_path)

        logger.info(f"Job {job_id} completed successfully")
        return result

    except Exception as e:
        error_message = str(e)
        logger.error(f"Job {job_id} failed: {error_message}")

        # Update job status: Failed
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.FAILED,
            progress=0,
            message=error_message
        )

        # Store error result
        error_result = {
            'job_id': job_id,
            'status': JobStatusEnum.FAILED.value,
            'error': error_message,
        }
        store_job_result(redis_client, job_id, error_result)

        # Re-raise exception for Celery
        raise


def update_job_status(
    redis_client,
    job_id: str,
    status: JobStatusEnum,
    progress: int = 0,
    message: str = ""
):
    """
    Update job status in Redis.

    Args:
        redis_client: Redis client instance
        job_id: Job identifier
        status: Job status enum
        progress: Progress percentage (0-100)
        message: Status message
    """
    status_key = f"job_status:{job_id}"
    status_data = {
        'job_id': job_id,
        'status': status.value,
        'progress': progress,
        'message': message,
    }

    # Store as hash in Redis
    redis_client.hset(status_key, mapping=status_data)

    # Set expiration (1 hour)
    redis_client.expire(status_key, 3600)


def store_job_result(redis_client, job_id: str, result: dict):
    """
    Store job result in Redis.

    Args:
        redis_client: Redis client instance
        job_id: Job identifier
        result: Result dictionary
    """
    import json

    result_key = f"job_result:{job_id}"

    # Store as JSON string
    redis_client.set(result_key, json.dumps(result))

    # Set expiration (1 hour)
    redis_client.expire(result_key, 3600)


def get_job_status(job_id: str) -> dict:
    """
    Get job status from Redis.

    Args:
        job_id: Job identifier

    Returns:
        Dict containing job status
    """
    redis_client = get_redis_client()
    status_key = f"job_status:{job_id}"

    status_data = redis_client.hgetall(status_key)

    if not status_data:
        return {
            'job_id': job_id,
            'status': 'not_found',
            'progress': 0,
            'message': 'Job not found',
        }

    return {
        'job_id': status_data.get('job_id', job_id),
        'status': status_data.get('status', 'unknown'),
        'progress': int(status_data.get('progress', 0)),
        'message': status_data.get('message', ''),
    }


def get_job_result(job_id: str) -> dict:
    """
    Get job result from Redis.

    Args:
        job_id: Job identifier

    Returns:
        Dict containing job result
    """
    import json

    redis_client = get_redis_client()
    result_key = f"job_result:{job_id}"

    result_data = redis_client.get(result_key)

    if not result_data:
        return {
            'job_id': job_id,
            'status': 'not_found',
            'error': 'Result not found or expired',
        }

    return json.loads(result_data)
