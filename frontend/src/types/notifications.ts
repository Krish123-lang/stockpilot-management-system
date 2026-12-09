export interface AppNotification {
  id: string;
  event_type: string;
  title: string;
  message: string;
  resource_type: string;
  resource_id: string | null;
  is_read: boolean;
  read_at: string | null;
  created_at: string;
}

export interface NotificationPreferences {
  low_stock: boolean;
  approvals: boolean;
  purchase_order_status: boolean;
  invoice_due: boolean;
}
