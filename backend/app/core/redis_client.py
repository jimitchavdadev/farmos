from redis.asyncio import Redis

from app.core.config import get_settings

_redis_client: Redis | None = None


def get_redis_client() -> Redis:
    global _redis_client
    if _redis_client is None:
        settings = get_settings()
        _redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def check_redis_health() -> bool:
    try:
        client = get_redis_client()
        return bool(await client.ping())
    except Exception:
        return False


async def cache_set_json(key: str, value: str, ttl_seconds: int = 120) -> None:
    try:
        client = get_redis_client()
        await client.setex(key, ttl_seconds, value)
    except Exception:
        return None


async def cache_get_json(key: str) -> str | None:
    try:
        client = get_redis_client()
        return await client.get(key)
    except Exception:
        return None
