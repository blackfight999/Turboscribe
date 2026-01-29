"""
Transcription API endpoints.
"""
import uuid
from fastapi import APIRouter, HTTPException, status
from app.models.schemas import (
    TranscriptionRequest,
    TranscriptionResponse,
    JobStatusResponse,
    TranscriptionResultResponse,
    JobStatusEnum,
    ErrorResponse,
)
from app.services.platform_detector import PlatformDetector
from app.tasks.transcription import (
    transcribe_video,
    get_job_status,
    get_job_result,
)

router = APIRouter()


@router.post(
    "/transcribe",
    response_model=TranscriptionResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Submit video for transcription",
    description="Submit a video URL for transcription. Returns a job ID to track progress."
)
async def submit_transcription(request: TranscriptionRequest):
    """
    Submit a video URL for transcription.

    Args:
        request: TranscriptionRequest containing URL and options

    Returns:
        TranscriptionResponse with job_id and status

    Raises:
        HTTPException: If URL is invalid or unsupported
    """
    # Validate URL and detect platform
    if not PlatformDetector.is_valid_url(request.url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "Invalid URL",
                "message": "Please enter a valid URL from YouTube, Instagram, TikTok, or Facebook"
            }
        )

    # Generate unique job ID
    job_id = str(uuid.uuid4())

    # Submit task to Celery
    try:
        transcribe_video.apply_async(
            args=[
                job_id,
                request.url,
                request.language.value,
                request.include_timestamps,
            ],
            task_id=job_id
        )

        # Initialize job status in Redis immediately to avoid race condition
        from app.core.redis import get_redis_client
        from app.tasks.transcription import update_job_status
        
        redis_client = get_redis_client()
        update_job_status(
            redis_client,
            job_id,
            JobStatusEnum.QUEUED,
            progress=0,
            message="Job queued..."
        )

        return TranscriptionResponse(
            job_id=job_id,
            status=JobStatusEnum.QUEUED,
            message="Transcription job created successfully"
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Job submission failed",
                "message": str(e)
            }
        )


@router.get(
    "/status/{job_id}",
    response_model=JobStatusResponse,
    summary="Get transcription job status",
    description="Check the status and progress of a transcription job."
)
async def get_transcription_status(job_id: str):
    """
    Get the status of a transcription job.

    Args:
        job_id: Unique job identifier

    Returns:
        JobStatusResponse with current status and progress

    Raises:
        HTTPException: If job not found
    """
    try:
        status_data = get_job_status(job_id)

        if status_data['status'] == 'not_found':
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "Job not found",
                    "message": "The requested job was not found or has expired"
                }
            )

        return JobStatusResponse(
            job_id=status_data['job_id'],
            status=JobStatusEnum(status_data['status']),
            progress=status_data['progress'],
            message=status_data['message']
        )

    except ValueError:
        # Invalid status enum
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Invalid job status",
                "message": "Job status data is corrupted"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Status check failed",
                "message": str(e)
            }
        )


@router.get(
    "/result/{job_id}",
    response_model=TranscriptionResultResponse,
    summary="Get transcription result",
    description="Retrieve the completed transcription text for a job."
)
async def get_transcription_result(job_id: str):
    """
    Get the result of a completed transcription job.

    Args:
        job_id: Unique job identifier

    Returns:
        TranscriptionResultResponse with transcription text and metadata

    Raises:
        HTTPException: If job not found or not completed
    """
    try:
        result_data = get_job_result(job_id)

        if result_data['status'] == 'not_found':
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": "Result not found",
                    "message": "The requested result was not found or has expired"
                }
            )

        # Check if job is completed
        job_status = JobStatusEnum(result_data['status'])

        if job_status == JobStatusEnum.FAILED:
            return TranscriptionResultResponse(
                job_id=job_id,
                status=job_status,
                error=result_data.get('error', 'Unknown error occurred')
            )

        if job_status != JobStatusEnum.COMPLETED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "error": "Job not completed",
                    "message": f"Job is currently in '{job_status.value}' state. Please check status first."
                }
            )

        # Return successful result
        return TranscriptionResultResponse(
            job_id=job_id,
            status=job_status,
            transcription=result_data.get('transcription'),
            detected_language=result_data.get('detected_language'),
            duration=result_data.get('duration'),
            platform=result_data.get('platform')
        )

    except ValueError:
        # Invalid status enum
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Invalid result data",
                "message": "Result data is corrupted"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Result retrieval failed",
                "message": str(e)
            }
        )


@router.delete(
    "/job/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancel or delete a job",
    description="Cancel a running job or delete job data."
)
async def delete_job(job_id: str):
    """
    Cancel or delete a transcription job.

    Args:
        job_id: Unique job identifier

    Returns:
        No content on success

    Raises:
        HTTPException: If job cannot be cancelled
    """
    from app.core.celery_app import celery_app
    from app.core.redis import get_redis_client

    try:
        # Revoke Celery task if running
        celery_app.control.revoke(job_id, terminate=True)

        # Delete job data from Redis
        redis_client = get_redis_client()
        redis_client.delete(f"job_status:{job_id}")
        redis_client.delete(f"job_result:{job_id}")

        return None

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Job deletion failed",
                "message": str(e)
            }
        )
