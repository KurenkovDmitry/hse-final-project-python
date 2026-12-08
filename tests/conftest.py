"""Изолированная SQLite-база для проверки HTTP API."""

from collections.abc import Generator

import pytest
from fakeredis import FakeRedis
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.container import get_auth_repository, get_student_repository
from app.infrastracture.persistence.auth import AuthRepository
from app.infrastracture.persistence.cache import RedisResponseCache
from app.infrastracture.persistence.students import StudentRepository
from app.main import app


@pytest.fixture
def anonymous_client(
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    """Создать приложение с пустой базой без авторизации."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    monkeypatch.setattr(main_module, "engine", engine)
    sessions = sessionmaker(bind=engine)
    app.dependency_overrides[get_student_repository] = lambda: (
        StudentRepository(sessions)
    )
    app.dependency_overrides[get_auth_repository] = lambda: AuthRepository(
        sessions
    )
    with TestClient(app) as test_client, FakeRedis() as redis_client:
        app.state.response_cache = RedisResponseCache(redis_client)
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client(anonymous_client: TestClient) -> TestClient:
    """Войти для проверки CRUD с реальной проверкой токена."""
    credentials = {"username": "student", "password": "test-password"}
    assert (
        anonymous_client.post(
            "/api/v1/auth/register", json=credentials
        ).status_code
        == 201
    )
    token = anonymous_client.post(
        "/api/v1/auth/login", json=credentials
    ).json()["access_token"]
    anonymous_client.headers["Authorization"] = f"Bearer {token}"
    return anonymous_client
