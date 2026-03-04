import redis.asyncio as aioredis
import hashlib
import json
from app.core.config import settings

redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)

CACHE_TTL = 3600  # 1 hour


def _make_key(question: str) -> str:
    """Create a stable cache key from the question string."""
    return "qa:" + hashlib.sha256(question.strip().lower().encode()).hexdigest()


async def get_cached_answer(question: str) -> str | None:
    """Return cached answer if it exists, else None."""
    key = _make_key(question)
    cached = await redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None


async def set_cached_answer(question: str, answer: str):
    """Store an answer in Redis with TTL."""
    key = _make_key(question)
    await redis_client.setex(key, CACHE_TTL, json.dumps(answer))
