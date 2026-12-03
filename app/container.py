"""Сохранение сообщений."""

from pathlib import Path

from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.application.ports.cache import ResponseCache
from app.application.use_cases.create_request import CreateRequest
from app.core.settings import Settings
from app.infrastracture.persistence.auth import AuthRepository
from app.infrastracture.persistence.json_storage import JsonStorage
from app.infrastracture.persistence.students import StudentRepository

create_request = CreateRequest(JsonStorage(Path("request")))
engine = create_engine(
    "sqlite:///students.db",
    connect_args={"check_same_thread": False},
)
student_repository = StudentRepository(sessionmaker(bind=engine))
auth_repository = AuthRepository(sessionmaker(bind=engine))


def get_student_repository() -> StudentRepository:
    """Передача репозитория."""
    return student_repository


def get_auth_repository() -> AuthRepository:
    """Сессии и пользователи."""
    return auth_repository


def get_response_cache(request: Request) -> ResponseCache:
    """Передать кеш."""
    cache: ResponseCache = request.app.state.response_cache
    return cache


def get_settings(request: Request) -> Settings:
    """Передать настройки."""
    settings: Settings = request.app.state.settings
    return settings
