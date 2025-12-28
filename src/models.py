from pydantic import BaseModel

class Task(BaseModel):
    name: str
    description: str
    completed: bool = False

class TaskCreate(BaseModel):
    name: str
    description: str

class TaskUpdate(BaseModel):
    name: str
    description: str
    completed: bool = False
