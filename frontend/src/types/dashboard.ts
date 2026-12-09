export interface DashboardData {
  total_products: number;
  active_skus: number;
  total_suppliers: number;
  total_warehouses: number;
  inventory_value: string;
  low_stock: number;
  out_of_stock: number;
  pending_orders: number;
  awaiting_approval: number;
  partially_received: number;
  recent_movements: Array<{ date: string; type: string; sku: string; quantity: string }>;
  recent_orders: Array<{ number: string; supplier: string; status: string; grand_total: string }>;
  top_issued: Array<{ sku: string; quantity: string }>;
  fast_moving: Array<{ sku: string; quantity: string }>;
  slow_moving: Array<{ sku: string; idle_days: number | null }>;
  inventory_turnover: string;
  monthly_purchasing: Array<{ month: string; total: string }>;
  comparison: {
    orders_current: number;
    orders_previous: number;
    movements_current: number;
    movements_previous: number;
  };
}

export interface DashboardFilters {
  date_from?: string;
  date_to?: string;
  warehouse?: string;
  category?: string;
}
