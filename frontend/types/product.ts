export interface Product {
  id: number;
  sku: string;
  name: string;
  description?: string;
  category: string;
  unit_price: number;
  reorder_level: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Pagination {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedProducts {
  items: Product[];
  pagination: Pagination;
}