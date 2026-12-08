"""Регистрация пользователей."""

from fastapi.testclient import TestClient


def test_register_success(anonymous_client: TestClient) -> None:
    """Регистрация."""
    response = anonymous_client.post(
        "/api/v1/auth/register",
        json={"username": "student", "password": "test-password"},
    )
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "username": "student",
    }


def test_register_duplicate(client: TestClient) -> None:
    """Повторная регистрация."""
    response = client.post(
        "/api/v1/auth/register",
        json={"username": "student", "password": "test-password"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Username already registered"
