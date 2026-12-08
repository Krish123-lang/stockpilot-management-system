export interface GRNItem {
  id: string;
  po_item: string;
  sku: string;
  received_quantity: string;
  rejected_quantity: string;
  damaged_quantity: string;
  batch_number: string;
  location: string;
}

export interface GoodsReceivedNote {
  id: string;
  number: string;
  purchase_order: string;
  order_number: string;
  received_date: string;
  warehouse: string;
  location: string;
  notes: string;
  items: GRNItem[];
}

export interface GRNPayload {
  purchase_order: string;
  warehouse: string;
  location: string;
  notes: string;
  idempotency_key: string;
  items: Array<{
    po_item: string;
    received_quantity: string;
    rejected_quantity: string;
    damaged_quantity: string;
    location: string;
  }>;
}
