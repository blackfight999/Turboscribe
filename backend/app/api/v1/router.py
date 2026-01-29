"""
API v1 router combining all endpoints.
"""
from fastapi import APIRouter
from app.api.v1.endpoints import transcription

api_router = APIRouter()

# Include transcription endpoints
api_router.include_router(
    transcription.router,
    prefix="/transcription",
    tags=["transcription"]
)
