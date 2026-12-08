"""Создание студента."""

from fastapi.testclient import TestClient


def test_create_student_success(client: TestClient) -> None:
    """Создание."""
    student = {
        "last_name": "Куренков",
        "first_name": "Дмитрий",
        "faculty": "БРАПС",
        "course": "Язык Python для разработчиков",
        "grade": 90,
    }
    response = client.post("/api/v1/students/", json=student)
    assert response.status_code == 201
    saved = response.json()
    assert saved == student | {"id": saved["id"]}
    assert client.get(f"/api/v1/students/{saved['id']}").json() == saved


def test_create_student_without_token(anonymous_client: TestClient) -> None:
    """Создание требует авторизации."""
    assert anonymous_client.post("/api/v1/students").status_code == 401
