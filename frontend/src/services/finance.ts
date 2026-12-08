import { apiClient } from "../lib/apiClient";
import type { Paginated } from "../types/catalog";
import type { Payment, SupplierInvoice } from "../types/finance";

export interface InvoicePayload {
  supplier: string;
  purchase_order?: string;
  invoice_date: string;
  due_date?: string;
  items: Array<{
    description: string;
    quantity: string;
    unit_price: string;
    po_item?: string;
  }>;
}

export interface PaymentPayload {
  invoice: string;
  amount: string;
  payment_date: string;
  method?: string;
  reference?: string;
  idempotency_key?: string;
}

export const financeService = {
  invoices: async (): Promise<Paginated<SupplierInvoice>> => {
    const { data } = await apiClient.get<Paginated<SupplierInvoice>>(
      "/api/v1/supplier-invoices"
    );
    return data;
  },
  payments: async (): Promise<Paginated<Payment>> => {
    const { data } = await apiClient.get<Paginated<Payment>>("/api/v1/payments");
    return data;
  },
  createInvoice: (payload: InvoicePayload) =>
    apiClient.post("/api/v1/supplier-invoices", payload),
  recordPayment: (payload: PaymentPayload) =>
    apiClient.post("/api/v1/payments", payload),
};
