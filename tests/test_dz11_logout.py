"""Выход пользователей."""

from fastapi.testclient import TestClient


def test_logout_success(client: TestClient) -> None:
    """Выход успешный."""
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/api/v1/students").status_code == 401


def test_logout_without_token(anonymous_client: TestClient) -> None:
    """Выход требует действующего токена."""
    response = anonymous_client.post("/api/v1/auth/logout")
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
