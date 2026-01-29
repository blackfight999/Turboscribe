"""
Audio extraction and processing service using FFmpeg.
"""
import os
import subprocess
from typing import Optional


class AudioExtractionError(Exception):
    """Custom exception for audio extraction errors."""
    pass


class AudioExtractor:
    """Process and extract audio using FFmpeg."""

    @staticmethod
    def convert_to_format(
        input_path: str,
        output_path: str,
        format: str = 'mp3',
        bitrate: str = '192k',
        sample_rate: int = 16000
    ) -> str:
        """
        Convert audio file to specified format.

        Args:
            input_path: Path to input audio file
            output_path: Path for output audio file
            format: Output format (mp3, wav, etc.)
            bitrate: Audio bitrate
            sample_rate: Audio sample rate (Whisper works best with 16kHz)

        Returns:
            Path to converted audio file

        Raises:
            AudioExtractionError: If conversion fails
        """
        try:
            command = [
                'ffmpeg',
                '-i', input_path,
                '-vn',  # No video
                '-acodec', 'libmp3lame' if format == 'mp3' else 'pcm_s16le',
                '-ab', bitrate,
                '-ar', str(sample_rate),
                '-y',  # Overwrite output file
                output_path
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )

            return output_path

        except subprocess.CalledProcessError as e:
            raise AudioExtractionError(
                f"FFmpeg conversion failed: {e.stderr}"
            )
        except FileNotFoundError:
            raise AudioExtractionError(
                "FFmpeg not found. Please install FFmpeg."
            )
        except Exception as e:
            raise AudioExtractionError(f"Audio conversion error: {str(e)}")

    @staticmethod
    def get_audio_duration(audio_path: str) -> float:
        """
        Get audio duration in seconds using FFmpeg.

        Args:
            audio_path: Path to audio file

        Returns:
            Duration in seconds

        Raises:
            AudioExtractionError: If duration extraction fails
        """
        try:
            command = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                audio_path
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )

            duration = float(result.stdout.strip())
            return duration

        except subprocess.CalledProcessError as e:
            raise AudioExtractionError(
                f"Failed to get audio duration: {e.stderr}"
            )
        except (ValueError, FileNotFoundError) as e:
            raise AudioExtractionError(
                f"Error processing audio duration: {str(e)}"
            )

    @staticmethod
    def normalize_audio(input_path: str, output_path: str) -> str:
        """
        Normalize audio volume for better transcription.

        Args:
            input_path: Path to input audio file
            output_path: Path for output audio file

        Returns:
            Path to normalized audio file

        Raises:
            AudioExtractionError: If normalization fails
        """
        try:
            command = [
                'ffmpeg',
                '-i', input_path,
                '-af', 'loudnorm',
                '-y',
                output_path
            ]

            subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )

            return output_path

        except subprocess.CalledProcessError as e:
            raise AudioExtractionError(
                f"Audio normalization failed: {e.stderr}"
            )

    @staticmethod
    def extract_audio_segment(
        input_path: str,
        output_path: str,
        start_time: float,
        duration: float
    ) -> str:
        """
        Extract a segment of audio.

        Args:
            input_path: Path to input audio file
            output_path: Path for output audio file
            start_time: Start time in seconds
            duration: Duration in seconds

        Returns:
            Path to extracted segment

        Raises:
            AudioExtractionError: If extraction fails
        """
        try:
            command = [
                'ffmpeg',
                '-i', input_path,
                '-ss', str(start_time),
                '-t', str(duration),
                '-c', 'copy',
                '-y',
                output_path
            ]

            subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True
            )

            return output_path

        except subprocess.CalledProcessError as e:
            raise AudioExtractionError(
                f"Audio segment extraction failed: {e.stderr}"
            )

    @staticmethod
    def is_ffmpeg_available() -> bool:
        """
        Check if FFmpeg is installed and available.

        Returns:
            True if FFmpeg is available, False otherwise
        """
        try:
            subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                check=True
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
