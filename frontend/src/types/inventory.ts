export interface InventoryBalance {
  id: string;
  variant: string;
  variant_sku: string;
  warehouse: string;
  location: string;
  on_hand: string;
  reserved: string;
  damaged: string;
  available: string;
  average_cost: string;
}

export interface StockMovement {
  id: string;
  variant: string;
  warehouse: string;
  location: string;
  movement_type: string;
  quantity: string;
  unit_cost: string;
  reference_type: string;
  reference_id: string | null;
  note: string;
  created_at: string;
}

export interface StockActionPayload {
  variant: string;
  warehouse: string;
  location: string;
  quantity: string;
  unit_cost?: string;
}

export interface AdjustmentPayload {
  variant: string;
  warehouse: string;
  location: string;
  quantity_delta: string;
  reason: string;
}

export interface TransferPayload {
  variant: string;
  from_warehouse: string;
  from_location: string;
  to_warehouse: string;
  to_location: string;
  quantity: string;
}
