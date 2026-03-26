import main
from fastapi.testclient import TestClient

client = TestClient(main.app)


def setup_function():
    main.tasks.clear()
    main.next_id = 1
    main.app.dependency_overrides = {}


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task_positive():
    payload = {
        "title": "Login testi",
        "description": "Login akışını kontrol et",
        "status": "todo"
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 200
    data = response.json()

    assert data["id"] == 1
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == payload["status"]


def test_create_task_negative_empty_title():
    payload = {
        "title": "",
        "description": "Boş title testi",
        "status": "todo"
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 422


def test_create_task_negative_invalid_status():
    payload = {
        "title": "Geçersiz status testi",
        "description": "Status yanlış",
        "status": "waiting"
    }

    response = client.post("/tasks", json=payload)

    assert response.status_code == 422


def test_list_tasks():
    client.post("/tasks", json={
        "title": "Task 1",
        "description": "Açıklama 1",
        "status": "todo"
    })

    client.post("/tasks", json={
        "title": "Task 2",
        "description": "Açıklama 2",
        "status": "done"
    })

    response = client.get("/tasks")

    assert response.status_code == 200
    data = response.json()

    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"


def test_get_task_by_id():
    create_response = client.post("/tasks", json={
        "title": "Detay testi",
        "description": "Tek task getir",
        "status": "in_progress"
    })

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Detay testi"
    assert data["description"] == "Tek task getir"
    assert data["status"] == "in_progress"


def test_get_invalid_task_id():
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_task():
    create_response = client.post("/tasks", json={
        "title": "Silinecek task",
        "description": "Delete testi",
        "status": "todo"
    })

    task_id = create_response.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}")

    assert delete_response.status_code == 200
    data = delete_response.json()

    assert data["message"] == "Task deleted successfully"
    assert data["deleted_task"]["id"] == task_id

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_invalid_task_id():
    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"