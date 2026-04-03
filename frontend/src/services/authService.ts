import api from './api';
import type { LoginRequest, TokenResponse, UserInfo } from '../types';

export const authService = {
  async login(data: LoginRequest): Promise<TokenResponse> {
    const { data: result } = await api.post('/auth/login', data);
    return result;
  },

  async getMe(): Promise<UserInfo> {
    const { data } = await api.get('/auth/me');
    return data;
  },
};
