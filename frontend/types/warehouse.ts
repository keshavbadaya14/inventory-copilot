export interface Warehouse {
  id: number;

  code: string;
  name: string;

  city: string;
  state: string;
  country: string;
  address: string;

  is_active: boolean;

  created_at: string;
  updated_at: string;
}

export interface PaginationInfo {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedWarehouses {
  items: Warehouse[];
  pagination: PaginationInfo;
}