"""Получение списка студента."""

from fastapi.testclient import TestClient


def test_students_success(client: TestClient) -> None:
    """Авторизированный пользователь получает список студентов."""
    response = client.get("/api/v1/students/")
    assert response.status_code == 200
    assert response.json() == []


def test_students_without_token(anonymous_client: TestClient) -> None:
    """Недоступный список студентов."""
    assert anonymous_client.get("/api/v1/students").status_code == 401
