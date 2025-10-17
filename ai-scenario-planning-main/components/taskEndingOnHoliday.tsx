'use client';

interface TaskItem {
  component_id: number;
  task_name: string;
  start: string;
  finish: string;
  actual_start: string | null;
  actual_finish: string | null;
  predecessors: number[];
  successors: number[];
}

export function TaskEndingOnHoliday({
  tasks,
  summary,
}: {
  tasks?: TaskItem[];
  summary?: string;
}) {
  if (!tasks || tasks.length === 0) {
    return <div className="text-gray-500">No tasks scheduled on holidays.</div>;
  }

  return (
    <div className="space-y-4">
      {summary && (
        <p className="text-sm font-semibold text-blue-600 dark:text-blue-400">
          {summary}
        </p>
      )}

      {tasks.map((task) => {
        const start = task.start;
        const finish = task.finish;
        const sameDay = start === finish;

        let holidaySentence = '';
        if (sameDay) {
          holidaySentence = ` It falls entirely on ${start}, which is a holiday.`;
        } else {
          holidaySentence = ` It starts on ${start} and ends on ${finish}, both of which are holidays.`;
        }

        return (
          <div key={task.component_id} className="text-sm space-y-2 text-gray-800 dark:text-gray-100">
            <p>
              <strong>{task.task_name.trim()}</strong> (ID: {task.component_id}) is scheduled from{' '}
              {start} to {finish}.{holidaySentence}
            </p>
          </div>
        );
      })}
    </div>
  );
}
