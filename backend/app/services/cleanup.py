"""
Cleanup service for temporary file management.
"""
import os
import time
import logging
from typing import List
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class CleanupService:
    """Handle cleanup of temporary files."""

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """
        Delete a single file.

        Args:
            file_path: Path to file to delete

        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted file: {file_path}")
                return True
            else:
                logger.warning(f"File not found for deletion: {file_path}")
                return False
        except Exception as e:
            logger.error(f"Failed to delete file {file_path}: {str(e)}")
            return False

    @staticmethod
    def delete_files(file_paths: List[str]) -> int:
        """
        Delete multiple files.

        Args:
            file_paths: List of file paths to delete

        Returns:
            Number of files successfully deleted
        """
        deleted_count = 0
        for file_path in file_paths:
            if CleanupService.delete_file(file_path):
                deleted_count += 1
        return deleted_count

    @staticmethod
    def delete_old_files(
        directory: str = None,
        max_age_seconds: int = 3600
    ) -> int:
        """
        Delete files older than specified age.

        Args:
            directory: Directory to clean (defaults to TEMP_DIR)
            max_age_seconds: Maximum age in seconds (default: 1 hour)

        Returns:
            Number of files deleted
        """
        if directory is None:
            directory = settings.TEMP_DIR

        if not os.path.exists(directory):
            logger.warning(f"Directory not found: {directory}")
            return 0

        deleted_count = 0
        current_time = time.time()

        try:
            for filename in os.listdir(directory):
                file_path = os.path.join(directory, filename)

                # Skip directories
                if os.path.isdir(file_path):
                    continue

                # Check file age
                file_age = current_time - os.path.getmtime(file_path)

                if file_age > max_age_seconds:
                    if CleanupService.delete_file(file_path):
                        deleted_count += 1

            logger.info(
                f"Cleanup completed: deleted {deleted_count} files older than "
                f"{max_age_seconds}s from {directory}"
            )

        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")

        return deleted_count

    @staticmethod
    def get_directory_size(directory: str = None) -> int:
        """
        Get total size of directory in bytes.

        Args:
            directory: Directory to measure (defaults to TEMP_DIR)

        Returns:
            Total size in bytes
        """
        if directory is None:
            directory = settings.TEMP_DIR

        if not os.path.exists(directory):
            return 0

        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    file_path = os.path.join(dirpath, filename)
                    if os.path.exists(file_path):
                        total_size += os.path.getsize(file_path)
        except Exception as e:
            logger.error(f"Error calculating directory size: {str(e)}")

        return total_size

    @staticmethod
    def cleanup_by_pattern(directory: str = None, pattern: str = "*.mp3") -> int:
        """
        Delete files matching a specific pattern.

        Args:
            directory: Directory to clean (defaults to TEMP_DIR)
            pattern: File pattern to match (e.g., "*.mp3", "*.tmp")

        Returns:
            Number of files deleted
        """
        if directory is None:
            directory = settings.TEMP_DIR

        if not os.path.exists(directory):
            return 0

        deleted_count = 0
        try:
            path = Path(directory)
            for file_path in path.glob(pattern):
                if file_path.is_file():
                    if CleanupService.delete_file(str(file_path)):
                        deleted_count += 1

            logger.info(
                f"Pattern cleanup completed: deleted {deleted_count} files "
                f"matching '{pattern}' from {directory}"
            )

        except Exception as e:
            logger.error(f"Error during pattern cleanup: {str(e)}")

        return deleted_count

    @staticmethod
    def ensure_temp_directory_exists() -> bool:
        """
        Ensure temporary directory exists.

        Returns:
            True if directory exists or was created successfully
        """
        try:
            os.makedirs(settings.TEMP_DIR, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Failed to create temp directory: {str(e)}")
            return False

    @staticmethod
    def cleanup_job_files(file_id: str) -> bool:
        """
        Delete all files associated with a specific job.

        Args:
            file_id: Job file identifier

        Returns:
            True if all files deleted successfully
        """
        try:
            # Find all files with this file_id
            file_patterns = [
                f"{file_id}.*",  # Any extension
            ]

            total_deleted = 0
            for pattern in file_patterns:
                deleted = CleanupService.cleanup_by_pattern(
                    directory=settings.TEMP_DIR,
                    pattern=pattern
                )
                total_deleted += deleted

            logger.info(f"Deleted {total_deleted} files for job {file_id}")
            return total_deleted > 0

        except Exception as e:
            logger.error(f"Error cleaning up job files: {str(e)}")
            return False
