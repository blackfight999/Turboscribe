"""
Redis connection and utilities.
"""
import redis
from app.config import settings


def get_redis_client() -> redis.Redis:
    """
    Get Redis client instance.

    Returns:
        Redis client
    """
    return redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        decode_responses=True
    )


def test_redis_connection() -> bool:
    """
    Test Redis connection.

    Returns:
        True if connection successful, False otherwise
    """
    try:
        client = get_redis_client()
        client.ping()
        return True
    except Exception:
        return False
