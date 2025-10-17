'use client';

import { motion } from 'framer-motion';
import { Button } from './ui/button';
import { ChatRequestOptions, CreateMessage, Message } from 'ai';
import { memo } from 'react';
import { lastDayOfDecade } from 'date-fns';

interface SuggestedActionsProps {
  chatId: string;
  append: (
    message: Message | CreateMessage,
    chatRequestOptions?: ChatRequestOptions,
  ) => Promise<string | null | undefined>;
}

function PureSuggestedActions({ chatId, append }: SuggestedActionsProps) {
  const suggestedActions = [
    {
      title: 'Please list out',
      label: 'the things you can do',
      action: 'Please list out the things you can do.',
    },
    {
      title: 'Move a task forward',
      label: `in time`,
      action: `Move a task forward in time`,
    },
    {
      title: 'Move a task',
      label: `backwards in time`,
      action: `Move a task backward in time`,
    },
    {
      title: 'Get the tasks that start or end',
      label: 'on a weekend for a given month and year',
      action: 'Get the tasks that start or end on a weekend for a given month and year',
    },
    {
      title: 'For a given year',
      label: 'get the tasks that start or end on a weekend',
      action: 'Get the tasks that start or end on a weekend for a given year',
    },
    {
      title: 'Identify if a task ',
      label: 'lands or not lands on a weekend',
      action: 'Identify if a task lands or not lands on a weekend',
    }
  ];

  return (
    <div className="grid sm:grid-cols-2 gap-2 w-full">
      {suggestedActions.map((suggestedAction, index) => (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 20 }}
          transition={{ delay: 0.05 * index }}
          key={`suggested-action-${suggestedAction.title}-${index}`}
          className={index > 1 ? 'hidden sm:block' : 'block'}
        >
          <Button
            variant="ghost"
            onClick={async () => {
              window.history.replaceState({}, '', `/chat/${chatId}`);

              append({
                role: 'user',
                content: suggestedAction.action,
              });
            }}
            className="text-left border rounded-xl px-4 py-3.5 text-sm flex-1 gap-1 sm:flex-col w-full h-auto justify-start items-start"
          >
            <span className="font-medium">{suggestedAction.title}</span>
            <span className="text-muted-foreground">
              {suggestedAction.label}
            </span>
          </Button>
        </motion.div>
      ))}
    </div>
  );
}

export const SuggestedActions = memo(PureSuggestedActions, () => true);
