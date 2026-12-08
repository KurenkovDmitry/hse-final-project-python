"""Вход пользователей."""

from fastapi.testclient import TestClient


def test_login_success(client: TestClient) -> None:
    """Правильные реквизиты."""
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "student", "password": "test-password"},
    )
    assert response.status_code == 200
    expected_scheme = "bearer"
    assert response.json()["token_type"] == expected_scheme
    token = response.json()["access_token"]
    assert token
    assert (
        client.get(
            "/api/v1/students", headers={"Authorization": f"Bearer {token}"}
        ).status_code
        == 200
    )


def test_login_wrong_password(client: TestClient) -> None:
    """Неверный пароль."""
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "student", "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert "access_token" not in response.json()
