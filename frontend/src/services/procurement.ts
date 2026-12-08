import { apiClient } from "../lib/apiClient";
import type { Paginated } from "../types/catalog";
import type { PurchaseOrder, Requisition } from "../types/procurement";

export interface RequisitionPayload {
  warehouse: string;
  justification: string;
  items: Array<{ variant: string; quantity: string }>;
}

export interface PurchaseOrderPayload {
  supplier: string;
  warehouse: string;
  order_date: string;
  expected_date?: string;
  items: Array<{
    variant: string;
    ordered_quantity: string;
    unit_cost: string;
  }>;
}

export const procurementService = {
  requisitions: async (): Promise<Paginated<Requisition>> => {
    const { data } = await apiClient.get<Paginated<Requisition>>(
      "/api/v1/requisitions"
    );
    return data;
  },
  purchaseOrders: async (): Promise<Paginated<PurchaseOrder>> => {
    const { data } = await apiClient.get<Paginated<PurchaseOrder>>(
      "/api/v1/purchase-orders"
    );
    return data;
  },
  createRequisition: (payload: RequisitionPayload) =>
    apiClient.post("/api/v1/requisitions", payload),
  requisitionAction: (id: string, action: string) =>
    apiClient.post(`/api/v1/requisitions/${id}/${action}`),
  createPurchaseOrder: (payload: PurchaseOrderPayload) =>
    apiClient.post("/api/v1/purchase-orders", payload),
  purchaseOrderAction: (id: string, action: string) =>
    apiClient.post(`/api/v1/purchase-orders/${id}/${action}`),
};
