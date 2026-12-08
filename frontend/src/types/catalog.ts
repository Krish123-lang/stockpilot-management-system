export interface Organization {
  id: string;
  name: string;
  slug: string;
}

export interface Category {
  id: string;
  name: string;
  code: string;
  is_active: boolean;
}

export interface ProductVariant {
  id: string;
  name: string;
  sku: string;
  cost_price: string;
  selling_price: string;
  is_active: boolean;
}

export interface Product {
  id: string;
  name: string;
  description: string;
  category: string;
  brand: string | null;
  status: string;
  variants: ProductVariant[];
}

export interface StorageLocation {
  id: string;
  name: string;
  code: string;
  is_active: boolean;
}

export interface Warehouse {
  id: string;
  name: string;
  code: string;
  city: string;
  is_active: boolean;
  locations: StorageLocation[];
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
