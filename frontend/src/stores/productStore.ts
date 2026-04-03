import { create } from 'zustand';
import type { Product } from '../types';
import { productService, type ProductFilters } from '../services/productService';

interface ProductState {
  products: Product[];
  total: number;
  loading: boolean;
  filters: ProductFilters;
  selectedProduct: Product | null;
  drawerOpen: boolean;

  setFilters: (filters: Partial<ProductFilters>) => void;
  fetchProducts: () => Promise<void>;
  selectProduct: (product: Product | null) => void;
  setDrawerOpen: (open: boolean) => void;
}

export const useProductStore = create<ProductState>((set, get) => ({
  products: [],
  total: 0,
  loading: false,
  filters: { page: 1, page_size: 10 },
  selectedProduct: null,
  drawerOpen: false,

  setFilters: (filters) => {
    set((state) => ({ filters: { ...state.filters, ...filters } }));
    get().fetchProducts();
  },

  fetchProducts: async () => {
    set({ loading: true });
    try {
      const data = await productService.list(get().filters);
      set({ products: data.items, total: data.total, loading: false });
    } catch {
      set({ loading: false });
    }
  },

  selectProduct: (product) => set({ selectedProduct: product, drawerOpen: !!product }),
  setDrawerOpen: (open) => set({ drawerOpen: open, selectedProduct: open ? get().selectedProduct : null }),
}));
