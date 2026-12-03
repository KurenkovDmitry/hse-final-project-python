"""Точка входа."""

import os
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis import Redis

from app.container import engine
from app.core.settings import load_settings
from app.domain.entities.student import Base
from app.infrastracture.persistence.cache import RedisResponseCache
from app.presentation.api.exception_handlers import register_exception_handlers
from app.presentation.api.router import api_router

MIN_SECRET_LENGTH = 32
MAX_SECRET_LENGTH = 256


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Подготовка таблиц."""
    secret = os.environ.get("JWT_SECRET_KEY", secrets.token_urlsafe(32))
    if not MIN_SECRET_LENGTH <= len(secret) <= MAX_SECRET_LENGTH:
        message = "JWT_SECRET_KEY must contain 32 to 256 characters"
        raise ValueError(message)
    _app.state.jwt_secret = secret
    settings = load_settings()
    _app.state.settings = settings
    redis_client = Redis.from_url(
        settings.redis_url,
        socket_connect_timeout=0.5,
        socket_timeout=0.5,
        max_connections=20,
    )
    _app.state.response_cache = RedisResponseCache(redis_client)
    Base.metadata.create_all(engine)
    try:
        yield
    finally:
        redis_client.close()
        engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(
    api_router,
    prefix="/api/v1",
)

register_exception_handlers(app)
