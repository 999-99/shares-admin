import { create } from 'zustand';
import type { Customer } from '../types';
import { customerService, type CustomerFilters } from '../services/customerService';

interface CustomerState {
  customers: Customer[];
  total: number;
  loading: boolean;
  filters: CustomerFilters;

  setFilters: (filters: Partial<CustomerFilters>) => void;
  fetchCustomers: () => Promise<void>;
}

export const useCustomerStore = create<CustomerState>((set, get) => ({
  customers: [],
  total: 0,
  loading: false,
  filters: { page: 1, page_size: 10 },

  setFilters: (filters) => {
    set((state) => ({ filters: { ...state.filters, ...filters } }));
    get().fetchCustomers();
  },

  fetchCustomers: async () => {
    set({ loading: true });
    try {
      const data = await customerService.list(get().filters);
      set({ customers: data.items, total: data.total, loading: false });
    } catch {
      set({ loading: false });
    }
  },
}));
