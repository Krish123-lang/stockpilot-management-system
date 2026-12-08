export interface SupplierProduct {
  id: string;
  variant: string;
  variant_sku: string;
  supplier_code: string;
  unit_price: string;
  is_preferred: boolean;
}

export interface Supplier {
  id: string;
  name: string;
  code: string;
  email: string;
  phone: string;
  city: string;
  tax_id: string;
  payment_terms_days: number;
  lead_time_days: number;
  status: string;
  products: SupplierProduct[];
}
