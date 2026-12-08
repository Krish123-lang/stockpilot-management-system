import { apiClient } from "../lib/apiClient";
import type { Paginated } from "../types/catalog";
import type { Supplier } from "../types/suppliers";

export interface SupplierPayload {
  name: string;
  code: string;
  email?: string;
  phone?: string;
  city?: string;
  tax_id?: string;
  payment_terms_days?: string;
  lead_time_days?: string;
}

export const supplierService = {
  list: async (): Promise<Paginated<Supplier>> => {
    const { data } = await apiClient.get<Paginated<Supplier>>("/api/v1/suppliers");
    return data;
  },
  create: async (payload: SupplierPayload): Promise<Supplier> => {
    const { data } = await apiClient.post<Supplier>("/api/v1/suppliers", payload);
    return data;
  },
};
