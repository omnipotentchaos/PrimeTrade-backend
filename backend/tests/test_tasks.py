"""
PrimeTrade Backend - Test Suite: Tasks

Tests for task CRUD operations, pagination, and access control.
"""


def _get_token(client, email="admin@test.com", username="admin_user"):
    """Helper: register a user and return the token."""
    resp = client.post("/api/v1/auth/register", json={
        "email": email,
        "username": username,
        "password": "SecurePass1",
    })
    return resp.json()["access_token"]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


class TestCreateTask:
    def test_create_task(self, client):
        token = _get_token(client)
        response = client.post("/api/v1/tasks/", json={
            "title": "My first task",
            "description": "Testing task creation",
            "priority": "high",
        }, headers=_auth(token))
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "My first task"
        assert data["priority"] == "high"
        assert data["status"] == "todo"

    def test_create_task_unauthenticated(self, client):
        response = client.post("/api/v1/tasks/", json={
            "title": "Should fail",
        })
        assert response.status_code == 401

    def test_create_task_missing_title(self, client):
        token = _get_token(client)
        response = client.post("/api/v1/tasks/", json={
            "description": "No title provided",
        }, headers=_auth(token))
        assert response.status_code == 422


class TestListTasks:
    def test_list_tasks_empty(self, client):
        token = _get_token(client)
        response = client.get("/api/v1/tasks/", headers=_auth(token))
        assert response.status_code == 200
        assert response.json()["total"] == 0

    def test_list_tasks_with_data(self, client):
        token = _get_token(client)
        for i in range(3):
            client.post("/api/v1/tasks/", json={
                "title": f"Task {i}",
            }, headers=_auth(token))
        response = client.get("/api/v1/tasks/", headers=_auth(token))
        assert response.json()["total"] == 3

    def test_list_tasks_pagination(self, client):
        token = _get_token(client)
        for i in range(5):
            client.post("/api/v1/tasks/", json={
                "title": f"Task {i}",
            }, headers=_auth(token))
        response = client.get("/api/v1/tasks/?page=1&per_page=2", headers=_auth(token))
        data = response.json()
        assert len(data["tasks"]) == 2
        assert data["total"] == 5
        assert data["total_pages"] == 3


class TestGetTask:
    def test_get_task(self, client):
        token = _get_token(client)
        create = client.post("/api/v1/tasks/", json={
            "title": "Fetch me",
        }, headers=_auth(token))
        task_id = create.json()["id"]

        response = client.get(f"/api/v1/tasks/{task_id}", headers=_auth(token))
        assert response.status_code == 200
        assert response.json()["title"] == "Fetch me"

    def test_get_task_not_found(self, client):
        token = _get_token(client)
        response = client.get("/api/v1/tasks/nonexistent-id", headers=_auth(token))
        assert response.status_code == 404


class TestUpdateTask:
    def test_update_task(self, client):
        token = _get_token(client)
        create = client.post("/api/v1/tasks/", json={
            "title": "Original title",
        }, headers=_auth(token))
        task_id = create.json()["id"]

        response = client.put(f"/api/v1/tasks/{task_id}", json={
            "title": "Updated title",
            "status": "in_progress",
        }, headers=_auth(token))
        assert response.status_code == 200
        assert response.json()["title"] == "Updated title"
        assert response.json()["status"] == "in_progress"


class TestDeleteTask:
    def test_delete_task(self, client):
        token = _get_token(client)
        create = client.post("/api/v1/tasks/", json={
            "title": "Delete me",
        }, headers=_auth(token))
        task_id = create.json()["id"]

        response = client.delete(f"/api/v1/tasks/{task_id}", headers=_auth(token))
        assert response.status_code == 200

        # Confirm deletion
        get_resp = client.get(f"/api/v1/tasks/{task_id}", headers=_auth(token))
        assert get_resp.status_code == 404


class TestTaskOwnership:
    def test_user_cannot_see_other_user_tasks(self, client):
        admin_token = _get_token(client, "admin@test.com", "admin_user")
        user_token = _get_token(client, "user@test.com", "regular_user")

        # Admin creates a task
        client.post("/api/v1/tasks/", json={
            "title": "Admin task",
        }, headers=_auth(admin_token))

        # Regular user's list should be empty (only sees their own tasks)
        response = client.get("/api/v1/tasks/", headers=_auth(user_token))
        assert response.json()["total"] == 0
