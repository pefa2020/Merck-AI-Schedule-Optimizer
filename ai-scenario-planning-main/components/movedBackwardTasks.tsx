'use client';

interface ModifiedTask {
  component_id: number;
  name: string;
  original_start: string;
  original_finish: string;
  new_start: string;
  new_finish: string;
  predecessors: number[];
  successors: number[];
}

export function MovedBackwardTasks({
  tasks,
  summary,
}: {
  tasks: ModifiedTask[];
  summary?: string;
}) {
  if (!tasks || tasks.length === 0) {
    return <div className="text-gray-500">No updated tasks found.</div>;
  }

  return (
    <div className="space-y-4">
      {summary && (
        <p className="text-sm font-semibold text-blue-600 dark:text-blue-400">{summary}</p>
      )}

      {tasks.map((task) => (
        <div key={task.component_id} className="text-sm space-y-1">
          <p className="font-medium text-gray-900 dark:text-white">
            🔙 {task.name} (ID: {task.component_id})
          </p>
          <p className="text-gray-800 dark:text-gray-100">
            <strong>Original:</strong> {task.original_start} → {task.original_finish}
          </p>
          <p className="text-gray-800 dark:text-gray-100">
            <strong>Updated:</strong> {task.new_start} → {task.new_finish}
          </p>
          <p className="text-gray-800 dark:text-gray-100">
            <strong>Predecessors:</strong>{' '}
            {task.predecessors.length ? task.predecessors.join(', ') : 'None'}
          </p>
          <p className="text-gray-800 dark:text-gray-100">
            <strong>Successors:</strong>{' '}
            {task.successors.length ? task.successors.join(', ') : 'None'}
          </p>
        </div>
      ))}
    </div>
  );
}
