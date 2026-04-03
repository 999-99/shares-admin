import { create } from 'zustand';
import type { UserInfo } from '../types';
import { authService } from '../services/authService';

interface AuthState {
  token: string | null;
  user: UserInfo | null;
  loading: boolean;
  initialized: boolean;

  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  initialize: () => Promise<void>;
  hasPermission: (permission: string) => boolean;
  hasMenuKey: (key: string) => boolean;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  token: localStorage.getItem('token'),
  user: null,
  loading: false,
  initialized: false,

  login: async (username, password) => {
    set({ loading: true });
    try {
      const result = await authService.login({ username, password });
      localStorage.setItem('token', result.access_token);
      set({ token: result.access_token });

      const user = await authService.getMe();
      set({ user, loading: false });
    } catch (error) {
      localStorage.removeItem('token');
      set({ token: null, user: null, loading: false });
      throw error;
    }
  },

  logout: () => {
    localStorage.removeItem('token');
    set({ token: null, user: null });
    window.location.href = '/login';
  },

  initialize: async () => {
    const token = localStorage.getItem('token');
    if (!token) {
      set({ initialized: true });
      return;
    }
    try {
      const user = await authService.getMe();
      set({ user, token, initialized: true });
    } catch {
      localStorage.removeItem('token');
      set({ token: null, user: null, initialized: true });
    }
  },

  hasPermission: (permission: string) => {
    const { user } = get();
    return user?.role?.permissions?.includes(permission) ?? false;
  },

  hasMenuKey: (key: string) => {
    const { user } = get();
    return user?.role?.menu_keys?.includes(key) ?? false;
  },
}));
