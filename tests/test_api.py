import pytest
import os
from fastapi.testclient import TestClient
from src.api import app, get_task_service_dep
from src.services import get_task_service, TaskService
from src.models import Task, TaskCreate, TaskUpdate

# Create a test client for the FastAPI app
client = TestClient(app)

# Use a separate test data file for API tests
TEST_DATA_FILE = "test_api_tasks.json"

@pytest.fixture(autouse=True)
def run_around_tests():
    # Setup: Create a TaskService instance configured with the test data file
    # and override the dependency in the FastAPI app.
    test_task_service = get_task_service(test_file_path=TEST_DATA_FILE)
    
    # Ensure a clean test data file before each test
    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)

    def override_get_task_service_dep():
        return test_task_service

    app.dependency_overrides[get_task_service_dep] = override_get_task_service_dep
    
    yield
    
    # Teardown: Clean up the test data file and clear dependency overrides
    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)
    app.dependency_overrides = {}

def test_list_all_tasks_empty():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []

def test_create_new_task():
    task_data = {"name": "Test Task", "description": "This is a test task."}
    response = client.post("/tasks", json=task_data)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Task"
    assert response.json()["description"] == "This is a test task."
    assert response.json()["completed"] == False

    # Verify it's in the list
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Test Task"

def test_create_duplicate_task():
    task_data = {"name": "Duplicate Task", "description": "First one."}
    client.post("/tasks", json=task_data)
    
    response = client.post("/tasks", json=task_data)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]

def test_get_single_task():
    task_data = {"name": "Single Task", "description": "Get just this one."}
    client.post("/tasks", json=task_data)

    response = client.get("/tasks/Single Task")
    assert response.status_code == 200
    assert response.json()["name"] == "Single Task"

def test_get_non_existent_task():
    response = client.get("/tasks/NonExistentTask")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_update_existing_task():
    task_data = {"name": "Update Me", "description": "Original description."}
    client.post("/tasks", json=task_data)

    update_data = {"name": "Update Me", "description": "Updated description.", "completed": True}
    response = client.put("/tasks/Update Me", json=update_data)
    assert response.status_code == 200
    assert response.json()["description"] == "Updated description."
    assert response.json()["completed"] == True

    # Verify it's updated in the list
    response = client.get("/tasks/Update Me")
    assert response.status_code == 200
    assert response.json()["description"] == "Updated description."

def test_update_non_existent_task():
    update_data = {"name": "NonExistent", "description": "New description."}
    response = client.put("/tasks/NonExistent", json=update_data)
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_delete_existing_task():
    task_data = {"name": "Delete Me", "description": "This task will be deleted."}
    client.post("/tasks", json=task_data)

    response = client.delete("/tasks/Delete Me")
    assert response.status_code == 204

    # Verify it's gone
    response = client.get("/tasks/Delete Me")
    assert response.status_code == 404

def test_delete_non_existent_task():
    response = client.delete("/tasks/NonExistentToDelete")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_toggle_task_completion():
    task_data = {"name": "Toggle Me", "description": "Toggle this task."}
    client.post("/tasks", json=task_data)

    # Initial state is false
    response = client.get("/tasks/Toggle Me")
    assert response.json()["completed"] == False

    # Toggle to true
    response = client.patch("/tasks/Toggle Me/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] == True

    # Verify state
    response = client.get("/tasks/Toggle Me")
    assert response.json()["completed"] == True

    # Toggle back to false
    response = client.patch("/tasks/Toggle Me/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] == False