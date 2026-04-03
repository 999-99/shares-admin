import api from './api';
import type { Product, PaginatedResponse } from '../types';

export interface ProductFilters {
  type?: string;
  status?: string;
  keyword?: string;
  page?: number;
  page_size?: number;
}

export const productService = {
  async list(filters: ProductFilters = {}): Promise<PaginatedResponse<Product>> {
    const params = Object.fromEntries(
      Object.entries(filters).filter(([, v]) => v !== undefined && v !== '')
    );
    const { data } = await api.get('/products', { params });
    return data;
  },

  async getById(id: string): Promise<Product> {
    const { data } = await api.get(`/products/${id}`);
    return data;
  },

  async create(product: Partial<Product>): Promise<Product> {
    const { data } = await api.post('/products', product);
    return data;
  },

  async update(id: string, product: Partial<Product>): Promise<Product> {
    const { data } = await api.put(`/products/${id}`, product);
    return data;
  },

  async getHolders(id: string) {
    const { data } = await api.get(`/products/${id}/holders`);
    return data;
  },
};
