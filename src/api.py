from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from src.services import get_task_service, TaskService
from src.models import Task, TaskCreate, TaskUpdate # TaskCreate and TaskUpdate will be added next

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allow your Next.js frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get TaskService instance
def get_task_service_dep() -> TaskService:
    """Provides a TaskService instance. This can be overridden for testing."""
    return get_task_service()

@app.get("/tasks", response_model=List[Task])
async def list_all_tasks(task_service: TaskService = Depends(get_task_service_dep)):
    """Retrieve a list of all tasks."""
    return task_service.list_tasks()

@app.post("/tasks", response_model=Task, status_code=201)
async def create_new_task(task_create: TaskCreate, task_service: TaskService = Depends(get_task_service_dep)):
    """Create a new task."""
    try:
        task = Task(name=task_create.name, description=task_create.description)
        created_task = task_service.create_task(task)
        return created_task
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/tasks/{task_name}", response_model=Task)
async def get_single_task(task_name: str, task_service: TaskService = Depends(get_task_service_dep)):
    """Retrieve a specific task by its name."""
    task = task_service.get_task(task_name)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_name}", response_model=Task)
async def update_existing_task(task_name: str, task_update: TaskUpdate, task_service: TaskService = Depends(get_task_service_dep)):
    """Update an existing task."""
    try:
        updated_task = task_service.update_task(task_name, Task(**task_update.model_dump()))
        if updated_task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return updated_task
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/tasks/{task_name}", status_code=204)
async def delete_existing_task(task_name: str, task_service: TaskService = Depends(get_task_service_dep)):
    """Delete a task by its name."""
    if not task_service.delete_task(task_name):
        raise HTTPException(status_code=404, detail="Task not found")

@app.patch("/tasks/{task_name}/toggle", response_model=Task)
async def toggle_task_completion(task_name: str, task_service: TaskService = Depends(get_task_service_dep)):
    """Toggle the completion status of a task."""
    task = task_service.toggle_task_completion(task_name)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
