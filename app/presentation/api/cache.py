"""Кеш."""

from collections.abc import Callable
from hashlib import sha256
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from app.application.ports.cache import ResponseCache


def cached_read[T](
    cache: ResponseCache,
    identity: str,
    adapter: TypeAdapter[T],
    read: Callable[[], T],
) -> T:
    """Перечитать данные."""
    namespace = str(Path.cwd().resolve())
    digest = sha256(f"{namespace}:{identity}".encode()).hexdigest()
    key = f"students-api:v1:{digest}"
    cached = cache.get(key)
    if cached is not None:
        try:
            return adapter.validate_json(cached)
        except ValidationError:
            pass
    response = read()
    cache.set(key, adapter.dump_json(response))
    return response
