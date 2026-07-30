export type TransactionType =
  | "INITIAL_STOCK"
  | "PURCHASE"
  | "SALE"
  | "RETURN"
  | "DAMAGE"
  | "ADJUSTMENT"
  | "TRANSFER_IN"
  | "TRANSFER_OUT";

export interface InventoryTransaction {
  id: number;

  product_id: number;
  product_name: string;
  sku: string;

  warehouse_id: number;
  warehouse_name: string;

  transaction_type: TransactionType;

  quantity: number;

  remarks?: string;

  created_at: string;
}

export interface Pagination {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedTransactions {
  items: InventoryTransaction[];
  pagination: Pagination;
}