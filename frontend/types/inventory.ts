export interface Inventory {
  id: number;

  product_id: number;
  product_name: string;
  sku: string;
  category: string;

  warehouse_id: number;
  warehouse_name: string;

  quantity: number;
  reserved_quantity: number;
  available_quantity: number;
}

export interface PaginationInfo {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedInventory {
  items: Inventory[];
  pagination: PaginationInfo;
}