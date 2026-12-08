export interface MatchFlag {
  id: string;
  flag_type: string;
  message: string;
  severity: string;
  reviewed: boolean;
}

export interface InvoiceItem {
  id: string;
  description: string;
  quantity: string;
  unit_price: string;
  line_total: string;
}

export interface SupplierInvoice {
  id: string;
  number: string;
  supplier: string;
  supplier_name: string;
  purchase_order: string | null;
  invoice_date: string;
  due_date: string | null;
  currency: string;
  subtotal: string;
  grand_total: string;
  paid_amount: string;
  outstanding: string;
  status: string;
  items: InvoiceItem[];
  flags: MatchFlag[];
}

export interface Payment {
  id: string;
  number: string;
  invoice: string;
  invoice_number: string;
  payment_date: string;
  amount: string;
  method: string;
  reference: string;
}
