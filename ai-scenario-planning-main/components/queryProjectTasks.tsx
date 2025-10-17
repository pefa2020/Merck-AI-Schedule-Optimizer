'use client';

import { useEffect, useState } from 'react';
import cx from 'classnames';

interface ProjectTask {
  id: string;
  name: string;
  startDate: string;
  endDate: string;
  duration: string;
  status: string;
}

export function ProjectTasks({ jsonUrl }: { jsonUrl: string }) {
  const [tasks, setTasks] = useState<ProjectTask[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchTasks() {
      try {
        const response = await fetch(jsonUrl);
        if (!response.ok) throw new Error('Failed to fetch project tasks');
        
        const data = await response.json();
        setTasks(data.tasks || []); // Assuming tasks are inside `data.tasks`
      } catch (err) {
        setError((err as Error).message);
      } finally {
        setLoading(false);
      }
    }

    fetchTasks();
  }, [jsonUrl]);

  if (loading) {
    return <div className="p-4 text-gray-500">Loading project tasks...</div>;
  }

  if (error) {
    return <div className="p-4 text-red-500">Error: {error}</div>;
  }

  return (
    <div className="flex flex-col gap-4 p-4 rounded-2xl bg-gray-100 max-w-[600px]">
      <h3 className="text-xl font-semibold text-gray-900">Project Tasks</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {tasks.length > 0 ? (
          tasks.map((task) => (
            <div key={task.id} className="p-3 border rounded-lg bg-white shadow">
              <h4 className="text-lg font-medium text-gray-800">{task.name}</h4>
              <p className="text-sm text-gray-600">
                <strong>Start:</strong> {new Date(task.startDate).toLocaleDateString()}
              </p>
              <p className="text-sm text-gray-600">
                <strong>End:</strong> {new Date(task.endDate).toLocaleDateString()}
              </p>
              <p className="text-sm text-gray-600">
                <strong>Duration:</strong> {task.duration}
              </p>
              <span className={cx(
                'px-2 py-1 rounded-full text-xs font-semibold',
                {
                  'bg-green-200 text-green-800': task.status === 'Completed',
                  'bg-yellow-200 text-yellow-800': task.status === 'In Progress',
                  'bg-red-200 text-red-800': task.status === 'Delayed',
                }
              )}>
                {task.status}
              </span>
            </div>
          ))
        ) : (
          <p className="text-gray-500">No tasks found.</p>
        )}
      </div>
    </div>
  );
}
