import type { AgentMessage } from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const agentService = {
  async chat(
    messages: AgentMessage[],
    onChunk: (text: string, done: boolean, thinking?: string) => void
  ): Promise<void> {
    const token = localStorage.getItem('token');
    const response = await fetch(`${API_URL}/agent/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify({ messages }),
    });

    if (!response.ok) {
      throw new Error(`Agent request failed: ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) throw new Error('No response body');

    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) {
        onChunk('', true);
        break;
      }

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const payload = line.slice(6).trim();
          if (payload === '[DONE]') {
            onChunk('', true);
            return;
          }
          try {
            const parsed = JSON.parse(payload);
            if (parsed.type === 'thinking') {
              onChunk('', false, parsed.content);
            } else {
              onChunk(parsed.content || '', false);
            }
          } catch {
            onChunk(payload, false);
          }
        }
      }
    }
  },
};
