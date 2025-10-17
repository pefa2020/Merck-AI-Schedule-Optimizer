import { openai } from '@ai-sdk/openai';
import { fireworks } from '@ai-sdk/fireworks';
import {
  customProvider,
  extractReasoningMiddleware,
  wrapLanguageModel,
} from 'ai';
import { ollama } from 'ollama-ai-provider';
import { google } from '@ai-sdk/google';


export const DEFAULT_CHAT_MODEL: string = 'chat-model-small';

export const myProvider = customProvider({
  languageModels: {
    // 'chat-model-small': ollama('gemma2:9b'),//ollama('llama3.1:latest'), //  // openai('gpt-4o-mini'),
    'chat-model-large': google('gemini-2.0-flash'), // openai('gpt-4o'),
    // 'Llama3.1': ollama('llama3.1:latest'),
    // 'chat-model-reasoning': wrapLanguageModel({
    //   model: fireworks('accounts/fireworks/models/deepseek-r1'),
    //   middleware: extractReasoningMiddleware({ tagName: 'think' }),
    // }),
    'title-model': google('gemini-2.0-flash'), //ollama('llama3.1:latest'), //openai('gpt-4-turbo'),
    'artifact-model': openai('gpt-4o-mini'),
  },
  imageModels: {
    'small-model': openai.image('dall-e-2'),
    'large-model': openai.image('dall-e-3'),
  },
});

interface ChatModel {
  id: string;
  name: string;
  description: string;
}

export const chatModels: Array<ChatModel> = [
  // {
  //   id: 'chat-model-small',
  //   name: 'Small model',
  //   description: 'Small model for fast, lightweight tasks',
  // },
  {
    id: 'chat-model-large',
    name: 'Google Gemini 2.0 Flash',
    description: 'Large model for complex, multi-step tasks',
  },
  // {
  //   id: 'Llama3.1',
  //   name: 'Llama 3.1 (Locally only)',
  //   description: 'Llama 3.1 (local) model for advanced tasks',
  // },
  // {
  //   id: 'chat-model-reasoning',
  //   name: 'Reasoning model',
  //   description: 'Uses advanced reasoning',
  // },
];
