"""
Pydantic models for request/response validation.
"""
from typing import Optional, Literal
from pydantic import BaseModel, HttpUrl, Field
from enum import Enum


class LanguageEnum(str, Enum):
    """Supported languages for transcription."""
    AUTO = "auto"
    ENGLISH = "en"
    THAI = "th"


class PlatformEnum(str, Enum):
    """Supported video platforms."""
    YOUTUBE = "youtube"
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    FACEBOOK = "facebook"
    UNKNOWN = "unknown"


class JobStatusEnum(str, Enum):
    """Job processing status."""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


# Request Models

class TranscriptionRequest(BaseModel):
    """Request model for transcription submission."""
    url: str = Field(
        ...,
        description="Video URL from supported platforms",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]
    )
    language: LanguageEnum = Field(
        default=LanguageEnum.AUTO,
        description="Language for transcription (auto-detect, en, or th)"
    )
    include_timestamps: bool = Field(
        default=False,
        description="Whether to include timestamps in transcription"
    )


# Response Models

class TranscriptionResponse(BaseModel):
    """Response model for transcription submission."""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatusEnum = Field(..., description="Job status")
    message: str = Field(..., description="Status message")


class JobStatusResponse(BaseModel):
    """Response model for job status check."""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatusEnum = Field(..., description="Job status")
    progress: int = Field(
        default=0,
        ge=0,
        le=100,
        description="Progress percentage (0-100)"
    )
    message: str = Field(..., description="Current status message")


class TranscriptionResultResponse(BaseModel):
    """Response model for completed transcription."""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatusEnum = Field(..., description="Job status")
    transcription: Optional[str] = Field(
        default=None,
        description="Full transcription text"
    )
    detected_language: Optional[str] = Field(
        default=None,
        description="Detected language code"
    )
    duration: Optional[float] = Field(
        default=None,
        description="Video duration in seconds"
    )
    platform: Optional[PlatformEnum] = Field(
        default=None,
        description="Detected platform"
    )
    error: Optional[str] = Field(
        default=None,
        description="Error message if failed"
    )


class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(default=None, description="Detailed error information")
