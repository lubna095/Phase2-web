import pytest
import os
import json
from pathlib import Path
from src.models import Task
from src.services import InMemoryTaskService, FileTaskService, TaskService, get_task_service

# --- Task Fixtures ---

@pytest.fixture
def sample_task() -> Task:
    """Provides a fresh sample task for each test."""
    return Task(name="test_task", description="A task for testing.", completed=False)

@pytest.fixture
def another_task() -> Task:
    """Provides another fresh sample task for each test."""
    return Task(name="another_task", description="Another task for testing.", completed=False)


# --- Service Fixtures ---

@pytest.fixture
def in_memory_service() -> InMemoryTaskService:
    """Fixture for a clean InMemoryTaskService instance."""
    return get_task_service("in-memory://")

@pytest.fixture
def file_service(tmp_path) -> FileTaskService:
    """Fixture for a clean FileTaskService instance with a temporary file."""
    test_file_path = tmp_path / "tasks.json"
    service = get_task_service(f"file://{test_file_path}")
    yield service
    # Teardown: Clean up the file after the test
    if os.path.exists(test_file_path):
        os.remove(test_file_path)


# --- Test Classes ---

@pytest.mark.parametrize("service_fixture", ["in_memory_service", "file_service"])
class TestTaskService:
    """Generic tests for any TaskService implementation."""

    @pytest.fixture(autouse=True)
    def service(self, request, service_fixture):
        """Injects the appropriate service fixture for the parametrized tests."""
        return request.getfixturevalue(service_fixture)

    def test_create_task(self, service: TaskService, sample_task: Task):
        """Test creating a new task."""
        created = service.create_task(sample_task)
        assert created.name == sample_task.name
        retrieved = service.get_task(sample_task.name)
        assert retrieved is not None
        assert retrieved.name == sample_task.name
        assert len(service.list_tasks()) == 1

    def test_create_existing_task_fails(self, service: TaskService, sample_task: Task):
        """Test that creating a task with an existing name raises an error."""
        service.create_task(sample_task)
        with pytest.raises(ValueError, match=f"Task with name '{sample_task.name}' already exists."):
            service.create_task(sample_task)

    def test_get_task(self, service: TaskService, sample_task: Task):
        """Test retrieving a task."""
        service.create_task(sample_task)
        retrieved = service.get_task(sample_task.name)
        assert retrieved == sample_task

    def test_get_nonexistent_task(self, service: TaskService):
        """Test that retrieving a non-existent task returns None."""
        retrieved = service.get_task("nonexistent")
        assert retrieved is None

    def test_list_tasks(self, service: TaskService, sample_task: Task, another_task: Task):
        """Test listing all tasks."""
        assert service.list_tasks() == []
        service.create_task(sample_task)
        service.create_task(another_task)
        tasks = service.list_tasks()
        assert len(tasks) == 2
        assert sample_task in tasks
        assert another_task in tasks

    def test_update_task(self, service: TaskService, sample_task: Task):
        """Test updating an existing task."""
        service.create_task(sample_task)
        updated_task_data = Task(name=sample_task.name, description="An updated description.", completed=sample_task.completed)
        updated = service.update_task(sample_task.name, updated_task_data)
        assert updated.description == "An updated description."
        retrieved = service.get_task(sample_task.name)
        assert retrieved.description == "An updated description."

    def test_delete_task(self, service: TaskService, sample_task: Task):
        """Test deleting a task."""
        service.create_task(sample_task)
        assert service.get_task(sample_task.name) is not None
        deleted = service.delete_task(sample_task.name)
        assert deleted is True
        assert service.get_task(sample_task.name) is None


class TestFileTaskServicePersistence:
    """Specific persistence tests for FileTaskService."""

    def test_persistence_across_instances(self, tmp_path, sample_task, another_task):
        """Test that tasks persist between different service instances."""
        test_file_path = tmp_path / "tasks.json"
        
        # First instance creates tasks
        service1 = get_task_service(f"file://{test_file_path}")
        service1.create_task(sample_task)
        service1.create_task(another_task)
        
        # Second instance should load the tasks created by the first
        service2 = get_task_service(f"file://{test_file_path}")
        tasks = service2.list_tasks()
        assert len(tasks) == 2
        assert sample_task in tasks
        assert another_task in tasks

    def test_data_is_written_to_file(self, tmp_path, sample_task):
        """Test that task data is physically written to the JSON file."""
        test_file_path = tmp_path / "tasks.json"
        service = get_task_service(f"file://{test_file_path}")
        service.create_task(sample_task)
        
        assert test_file_path.exists()
        
        with open(test_file_path, "r") as f:
            data_from_disk = json.load(f)
            
        assert sample_task.name in data_from_disk
        assert data_from_disk[sample_task.name]['description'] == sample_task.description