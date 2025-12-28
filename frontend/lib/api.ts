// frontend/lib/api.ts

// Define the Task interface to match the backend Task model
export interface Task {
  name: string;
  description: string;
  completed: boolean;
}

const API_BASE_URL = 'http://localhost:8000';

export async function getAllTasks(): Promise<Task[]> {
  const response = await fetch(`${API_BASE_URL}/tasks`);
  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }
  return response.json();
}

export async function addTask(name: string, description: string): Promise<Task> {
  const response = await fetch(`${API_BASE_URL}/tasks`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ name, description }),
  });
  if (!response.ok) {
    const errorBody = await response.json();
    throw new Error(`HTTP error! status: ${response.status} - ${errorBody.detail || response.statusText}`);
  }
  return response.json();
}

export async function updateTask(originalName: string, name: string, description: string, completed: boolean): Promise<Task> {
  const response = await fetch(`${API_BASE_URL}/tasks/${originalName}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ name, description, completed }),
  });
  if (!response.ok) {
    const errorBody = await response.json();
    throw new Error(`HTTP error! status: ${response.status} - ${errorBody.detail || response.statusText}`);
  }
  return response.json();
}

export async function deleteTask(name: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/tasks/${name}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    const errorBody = await response.json();
    throw new Error(`HTTP error! status: ${response.status} - ${errorBody.detail || response.statusText}`);
  }
}

export async function toggleTask(name: string): Promise<Task> {
  const response = await fetch(`${API_BASE_URL}/tasks/${name}/toggle`, {
    method: 'PATCH',
  });
  if (!response.ok) {
    const errorBody = await response.json();
    throw new Error(`HTTP error! status: ${response.status} - ${errorBody.detail || response.statusText}`);
  }
  return response.json();
}

export { Task };
