import { create } from 'zustand';
import type { AgentMessage } from '../types';
import { agentService } from '../services/agentService';

interface AgentState {
  messages: AgentMessage[];
  loading: boolean;
  panelOpen: boolean;

  sendMessage: (content: string) => Promise<void>;
  setPanelOpen: (open: boolean) => void;
  clearMessages: () => void;
}

export const useAgentStore = create<AgentState>((set, get) => ({
  messages: [],
  loading: false,
  panelOpen: false,

  sendMessage: async (content) => {
    const userMsg: AgentMessage = {
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };

    const assistantMsg: AgentMessage = {
      role: 'assistant',
      content: '',
      thinking: [],
      timestamp: new Date().toISOString(),
    };

    set((state) => ({
      messages: [...state.messages, userMsg, assistantMsg],
      loading: true,
    }));

    try {
      await agentService.chat(
        get().messages.filter((m) => m.content),
        (text, done, thinking) => {
          if (done) {
            set({ loading: false });
            return;
          }
          set((state) => {
            const msgs = [...state.messages];
            const last = msgs[msgs.length - 1];
            if (last.role === 'assistant') {
              if (thinking) {
                const newThinking = [...(last.thinking || []), thinking];
                msgs[msgs.length - 1] = { ...last, thinking: newThinking };
              } else {
                msgs[msgs.length - 1] = { ...last, content: last.content + text };
              }
            }
            return { messages: msgs };
          });
        }
      );
    } catch {
      set((state) => {
        const msgs = [...state.messages];
        const last = msgs[msgs.length - 1];
        if (last.role === 'assistant') {
          msgs[msgs.length - 1] = { ...last, content: '抱歉，请求出错了，请稍后重试。' };
        }
        return { messages: msgs, loading: false };
      });
    }
  },

  setPanelOpen: (open) => set({ panelOpen: open }),
  clearMessages: () => set({ messages: [] }),
}));
