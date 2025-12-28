import json
import os
import tempfile
from abc import ABC, abstractmethod
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse

from src.models import Task

DATA_FILE = 'data/tasks.json'

# --- Helper Functions for File-based Persistence ---

def _load_tasks_from_file(file_path: Path) -> Dict[str, Task]:
    """Loads tasks from a JSON file."""
    if not file_path.exists():
        return {}
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            # Handle empty file
            content = f.read()
            if not content:
                return {}
            tasks_data = json.loads(content)
        return {name: Task(**data) for name, data in tasks_data.items()}
    except (json.JSONDecodeError, FileNotFoundError):
        return {}

def _save_tasks_to_file(file_path: Path, tasks_dict: Dict[str, Task]) -> None:
    """Saves tasks to a JSON file atomically."""
    os.makedirs(file_path.parent, exist_ok=True)
    temp_file = tempfile.NamedTemporaryFile(mode="w", delete=False, encoding="utf-8", dir=file_path.parent)
    try:
        json.dump({name: task.model_dump() for name, task in tasks_dict.items()}, temp_file, indent=4)
        temp_file.flush()
        os.fsync(temp_file.fileno())
    except Exception as e:
        temp_file.close()
        os.remove(temp_file.name)
        raise e
    finally:
        temp_file.close()
    os.replace(temp_file.name, file_path)


# --- Abstract Base Class for Task Service ---

class TaskService(ABC):
    """Abstract Base Class for task management services."""

    @abstractmethod
    def create_task(self, task: Task) -> Task:
        """Creates a new task."""
        pass

    @abstractmethod
    def get_task(self, name: str) -> Optional[Task]:
        """Retrieves a task by its name."""
        pass

    @abstractmethod
    def list_tasks(self) -> List[Task]:
        """Returns a list of all tasks."""
        pass

    @abstractmethod
    def update_task(self, name: str, task_update: Task) -> Optional[Task]:
        """Updates an existing task."""
        pass

    @abstractmethod
    def delete_task(self, name: str) -> bool:
        """Deletes a task by its name."""
        pass

    @abstractmethod
    def toggle_task_completion(self, name: str) -> Optional[Task]:
        """Toggles the completion status of a task."""
        pass


# --- Service Implementations ---

class InMemoryTaskService(TaskService):
    """In-memory implementation of the TaskService. Data is not persisted."""
    def __init__(self):
        self._tasks: Dict[str, Task] = {}

    def create_task(self, task: Task) -> Task:
        if task.name in self._tasks:
            raise ValueError(f"Task with name '{task.name}' already exists.")
        self._tasks[task.name] = task
        return task

    def get_task(self, name: str) -> Optional[Task]:
        return self._tasks.get(name)

    def list_tasks(self) -> List[Task]:
        return list(self._tasks.values())

    def update_task(self, name: str, task_update: Task) -> Optional[Task]:
        if name not in self._tasks:
            return None
        if name != task_update.name:
            if task_update.name in self._tasks:
                raise ValueError(f"Task with name '{task_update.name}' already exists.")
            del self._tasks[name]
        self._tasks[task_update.name] = task_update
        return task_update

    def delete_task(self, name: str) -> bool:
        if name in self._tasks:
            del self._tasks[name]
            return True
        return False

    def toggle_task_completion(self, name: str) -> Optional[Task]:
        task = self.get_task(name)
        if task:
            task.completed = not task.completed
            return task
        return None

class FileTaskService(TaskService):
    """File-based (JSON) implementation of the TaskService."""
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self._tasks: Dict[str, Task] = {} # Initialize empty, then load
        self.load_tasks()

    def load_tasks(self) -> None:
        """Loads tasks from the file system into _tasks."""
        self._tasks = _load_tasks_from_file(self.file_path)

    def save_tasks(self) -> None:
        """Saves tasks from _tasks to the file system."""
        os.makedirs(self.file_path.parent, exist_ok=True)
        _save_tasks_to_file(self.file_path, self._tasks)

    def create_task(self, task: Task) -> Task:
        if task.name in self._tasks:
            raise ValueError(f"Task with name '{task.name}' already exists.")
        self._tasks[task.name] = task
        self.save_tasks()
        return task

    def get_task(self, name: str) -> Optional[Task]:
        return self._tasks.get(name)

    def list_tasks(self) -> List[Task]:
        return list(self._tasks.values())

    def update_task(self, name: str, task_update: Task) -> Optional[Task]:
        if name not in self._tasks:
            return None
        if name != task_update.name:
            if task_update.name in self._tasks:
                raise ValueError(f"Task with name '{task_update.name}' already exists.")
            del self._tasks[name]
        self._tasks[task_update.name] = task_update
        self.save_tasks()
        return task_update

    def delete_task(self, name: str) -> bool:
        if name in self._tasks:
            del self._tasks[name]
            self.save_tasks()
            return True
        return False
    
    def toggle_task_completion(self, name: str) -> Optional[Task]:
        task = self.get_task(name)
        if task:
            task.completed = not task.completed
            self.save_tasks()
            return task
        return None


# --- Service Factory ---

def get_task_service(storage_uri: str = "file://data/tasks.json", test_file_path: Optional[str] = None) -> TaskService:
    """
    Factory function to get the appropriate task service based on the storage URI.
    
    Args:
        storage_uri: The URI specifying the storage backend.
                     Examples: 'in-memory://', 'file:///path/to/tasks.json'
        test_file_path: Optional. If provided, overrides the storage_uri for FileTaskService, 
                        intended for testing to use a specific test file.
                     
    Returns:
        An instance of a TaskService implementation.
    """
    if test_file_path:
        return FileTaskService(file_path=test_file_path)

    parsed_uri = urlparse(storage_uri)
    
    if parsed_uri.scheme == "in-memory":
        return InMemoryTaskService()
    elif parsed_uri.scheme == "file":
        # Manually extract path, as urlparse can be quirky with file:// schemes
        path = storage_uri.replace("file://", "")
        if not path:
             path = DATA_FILE
        return FileTaskService(file_path=path)
    else:
        raise ValueError(f"Unsupported storage URI scheme: {parsed_uri.scheme}")