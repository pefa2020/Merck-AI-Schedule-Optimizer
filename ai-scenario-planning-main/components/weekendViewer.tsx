'use client';

import React from 'react';

interface Task {
  component_id: number;
  task_name: string;
  start: string;
  finish: string;
  actual_start: string | null;
  actual_finish: string | null;
  predecessors: number[];
  successors: number[];
  holiday_conflict?: 'Yes' | 'No';
  spans_holiday?: 'Yes' | 'No';
}

interface WeekendViewerProps {
  tasks: Task[];
  title?: string;
}

export default function WeekendViewer({ tasks, title }: WeekendViewerProps) {
  if (!Array.isArray(tasks) || tasks.length === 0) {
    return <p className="text-gray-500 italic">No tasks start or end on weekends.</p>;
  }  
  console.log("WeekendViewer data: ", tasks);
  return (
    <div className="space-y-4">
      {title && <h2 className="text-lg font-semibold text-blue-600 dark:text-blue-400">{title}</h2>}

      {tasks.map((task) => (
        <div
          key={task.component_id}
          className="border border-gray-300 p-4 rounded-md shadow-sm bg-white dark:bg-gray-800"
        >
          <p className="text-sm font-semibold">
            #{task.component_id} — {task.task_name}
          </p>
          <p className="text-xs text-gray-600 dark:text-gray-300">
            🗓 {task.start} → {task.finish}
          </p>
        </div>
      ))}
    </div>
  );
}