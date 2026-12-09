export interface StockAlert {
  sku: string;
  warehouse: string;
  type: "low_stock" | "out_of_stock" | "overstock" | "slow_moving" | "dead_stock";
  quantity?: string;
  idle_days?: number | null;
}

export interface ReorderSuggestion {
  id: string;
  sku: string;
  warehouse_name: string;
  available: string;
  average_daily_demand: string;
  lead_time_days: number;
  safety_stock: string;
  reorder_point: string;
  incoming_quantity: string;
  suggested_order_quantity: string;
}
