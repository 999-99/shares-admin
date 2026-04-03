import { describe, it, expect, beforeEach } from 'vitest';
import { useAuthStore } from '../../stores/authStore';
import type { UserInfo, Role } from '../../types';

const mockRole: Role = {
  id: 'role-1',
  name: 'admin',
  description: 'Admin',
  permissions: ['dashboard:view', 'products:view', 'products:edit', 'users:manage'],
  menu_keys: ['dashboard', 'products', 'customers', 'user-management'],
  created_at: '2026-01-01T00:00:00',
};

const mockUser: UserInfo = {
  id: 'user-1',
  username: 'admin',
  display_name: 'Admin',
  email: 'admin@test.com',
  role_id: 'role-1',
  is_active: true,
  created_at: '2026-01-01T00:00:00',
  updated_at: '2026-01-01T00:00:00',
  role: mockRole,
};

describe('authStore', () => {
  beforeEach(() => {
    localStorage.clear();
    useAuthStore.setState({
      token: null,
      user: null,
      loading: false,
      initialized: false,
    });
  });

  it('should start with no user and no token', () => {
    const state = useAuthStore.getState();
    expect(state.user).toBeNull();
    expect(state.token).toBeNull();
    expect(state.initialized).toBe(false);
  });

  it('hasPermission returns false when no user', () => {
    expect(useAuthStore.getState().hasPermission('dashboard:view')).toBe(false);
  });

  it('hasPermission returns true for granted permission', () => {
    useAuthStore.setState({ user: mockUser });
    expect(useAuthStore.getState().hasPermission('dashboard:view')).toBe(true);
    expect(useAuthStore.getState().hasPermission('products:edit')).toBe(true);
  });

  it('hasPermission returns false for missing permission', () => {
    useAuthStore.setState({ user: mockUser });
    expect(useAuthStore.getState().hasPermission('agent:admin')).toBe(false);
  });

  it('hasMenuKey returns correct values', () => {
    useAuthStore.setState({ user: mockUser });
    expect(useAuthStore.getState().hasMenuKey('dashboard')).toBe(true);
    expect(useAuthStore.getState().hasMenuKey('user-management')).toBe(true);
    expect(useAuthStore.getState().hasMenuKey('nonexistent')).toBe(false);
  });

  it('hasMenuKey returns false when user has no role', () => {
    useAuthStore.setState({ user: { ...mockUser, role: null } });
    expect(useAuthStore.getState().hasMenuKey('dashboard')).toBe(false);
  });

  it('logout clears state and localStorage', () => {
    localStorage.setItem('token', 'abc');
    useAuthStore.setState({ token: 'abc', user: mockUser });

    // Mock window.location.href setter
    const original = window.location.href;
    Object.defineProperty(window, 'location', {
      value: { ...window.location, href: original },
      writable: true,
    });

    useAuthStore.getState().logout();
    expect(useAuthStore.getState().token).toBeNull();
    expect(useAuthStore.getState().user).toBeNull();
    expect(localStorage.getItem('token')).toBeNull();
  });
});
