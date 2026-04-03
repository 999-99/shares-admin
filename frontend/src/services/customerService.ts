import api from './api';
import type { Customer, Holding, FollowUp, PaginatedResponse } from '../types';

export interface CustomerFilters {
  keyword?: string;
  risk_preference?: string;
  page?: number;
  page_size?: number;
}

export const customerService = {
  async list(filters: CustomerFilters = {}): Promise<PaginatedResponse<Customer>> {
    const params = Object.fromEntries(
      Object.entries(filters).filter(([, v]) => v !== undefined && v !== '')
    );
    const { data } = await api.get('/customers', { params });
    return data;
  },

  async getById(id: string): Promise<Customer> {
    const { data } = await api.get(`/customers/${id}`);
    return data;
  },

  async create(customer: Partial<Customer>): Promise<Customer> {
    const { data } = await api.post('/customers', customer);
    return data;
  },

  async getHoldings(customerId: string): Promise<Holding[]> {
    const { data } = await api.get(`/customers/${customerId}/holdings`);
    return data;
  },

  async addHolding(customerId: string, holding: Partial<Holding>): Promise<Holding> {
    const { data } = await api.post(`/customers/${customerId}/holdings`, holding);
    return data;
  },

  async getFollowUps(customerId: string): Promise<FollowUp[]> {
    const { data } = await api.get(`/customers/${customerId}/follow-ups`);
    return data;
  },

  async addFollowUp(customerId: string, followUp: Partial<FollowUp>): Promise<FollowUp> {
    const { data } = await api.post(`/customers/${customerId}/follow-ups`, followUp);
    return data;
  },
};
