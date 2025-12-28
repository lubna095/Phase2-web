'use client';

import { useState, useEffect, useCallback } from 'react';
import { getAllTasks, addTask, deleteTask, toggleTask, updateTask, Task } from '../lib/api';
import TaskForm from '../components/TaskForm';
import TaskList from '../components/TaskList';



export default function Home() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data: Task[] = await getAllTasks();
      setTasks(data);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  const handleAddTask = async (name: string, description: string) => {
    try {
      await addTask(name, description);
      await fetchTasks(); // Re-fetch tasks to update the list
    } catch (e: any) {
      // Error handled by TaskForm, but can also be handled here if needed
      throw e; // Re-throw to allow TaskForm to show error
    }
  };

  const handleDeleteTask = async (name: string) => {
    try {
      await deleteTask(name);
      await fetchTasks(); // Re-fetch tasks to update the list
    } catch (e: any) {
      // Error handled by TaskItem, but can also be handled here if needed
      throw e; // Re-throw to allow TaskItem to show error
    }
  };

  const handleToggleTask = async (name: string) => {
    try {
      await toggleTask(name);
      await fetchTasks(); // Re-fetch tasks to update the list
    } catch (e: any) {
      // Error handled by TaskItem, but can also be handled here if needed
      throw e; // Re-throw to allow TaskItem to show error
    }
  };

  const handleUpdateTask = async (originalName: string, name: string, description: string, completed: boolean) => {
    try {
      await updateTask(originalName, name, description, completed);
      await fetchTasks(); // Re-fetch tasks to update the list
    } catch (e: any) {
      // Error handled by TaskItem, but can also be handled here if needed
      throw e; // Re-throw to allow TaskItem to show error
    }
  };

  if (loading) {
    return <div className="p-4">Loading tasks...</div>;
  }

  if (error) {
    return <div className="p-4 text-red-500">Error: {error}</div>;
  }

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center justify-center p-4">
      <TaskForm onAddTask={handleAddTask} />
      <TaskList 
        tasks={tasks} 
        onToggleTask={handleToggleTask} 
        onDeleteTask={handleDeleteTask} 
        onUpdateTask={handleUpdateTask} 
      />
    </div>
  );
}