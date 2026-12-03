"""Redis."""

import logging

from redis import Redis
from redis.exceptions import RedisError

from app.core.settings import CACHE_TTL_SECONDS

logger = logging.getLogger(__name__)


class RedisResponseCache:
    """Redis response cache."""

    def __init__(self, client: Redis) -> None:
        """Принять подключение."""
        self.client = client

    def get(self, key: str) -> bytes | None:
        """Возврат."""
        try:
            value = self.client.get(key)
        except RedisError:
            logger.warning("Redis error")
            return None
        return value if isinstance(value, bytes) else None

    def set(self, key: str, value: bytes) -> None:
        """Сохранение."""
        try:
            self.client.set(key, value, ex=CACHE_TTL_SECONDS)
        except RedisError:
            logger.warning("Redis error - response was not cached")
