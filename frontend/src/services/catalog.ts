import { apiClient } from "../lib/apiClient";
import type {
  Category,
  Paginated,
  Product,
  Warehouse,
} from "../types/catalog";

export interface ProductPayload {
  name: string;
  category: string;
  variants: Array<{
    name: string;
    cost_price: string;
    selling_price: string;
  }>;
}

export interface WarehousePayload {
  name: string;
  code: string;
  city?: string;
}

export const catalogService = {
  products: async (search: string): Promise<Paginated<Product>> => {
    const { data } = await apiClient.get<Paginated<Product>>("/api/v1/products", {
      params: { search, page_size: 25 },
    });
    return data;
  },
  categories: async (): Promise<Paginated<Category>> => {
    const { data } = await apiClient.get<Paginated<Category>>("/api/v1/categories");
    return data;
  },
  warehouses: async (): Promise<Paginated<Warehouse>> => {
    const { data } = await apiClient.get<Paginated<Warehouse>>("/api/v1/warehouses");
    return data;
  },
  createCategory: async (payload: { name: string; code: string }): Promise<Category> => {
    const { data } = await apiClient.post<Category>("/api/v1/categories", payload);
    return data;
  },
  createProduct: async (payload: ProductPayload): Promise<Product> => {
    const { data } = await apiClient.post<Product>("/api/v1/products", payload);
    return data;
  },
  createWarehouse: async (payload: WarehousePayload): Promise<Warehouse> => {
    const { data } = await apiClient.post<Warehouse>("/api/v1/warehouses", payload);
    return data;
  },
};
