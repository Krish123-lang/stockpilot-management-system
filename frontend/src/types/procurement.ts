export interface RequisitionItem {
  id: string;
  variant: string;
  sku: string;
  quantity: string;
  note: string;
}

export interface Requisition {
  id: string;
  number: string;
  warehouse: string;
  requested_by_email: string;
  required_date: string | null;
  justification: string;
  status: string;
  items: RequisitionItem[];
  created_at: string;
}

export interface POItem {
  id: string;
  variant: string;
  sku: string;
  ordered_quantity: string;
  received_quantity: string;
  rejected_quantity: string;
  unit_cost: string;
  line_total: string;
}

export interface PurchaseOrder {
  id: string;
  number: string;
  supplier: string;
  supplier_name: string;
  warehouse: string;
  order_date: string;
  expected_date: string | null;
  currency: string;
  subtotal: string;
  grand_total: string;
  status: string;
  items: POItem[];
}
