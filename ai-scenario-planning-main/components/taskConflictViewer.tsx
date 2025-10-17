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

export default function TaskConflictViewer({ tasks }: { tasks: Task[] }) {
  console.log("componet for holiday: ", tasks)
  if (!tasks || tasks.length === 0) {
    return <p className="text-gray-500 italic">No tasks matched the criteria.</p>;
  }

  return (
    <div className="space-y-4">
      {tasks.map((task) => (
        <div
          key={task.component_id}
          className="border border-gray-300 p-4 rounded-md shadow-sm bg-white dark:bg-gray-800"
        >
          <p className="text-sm font-semibold">#{task.component_id} — {task.task_name}</p>
          <p className="text-xs">🗓 {task.start} → {task.finish}</p>
        </div>
      ))}
    </div>
  );
}
