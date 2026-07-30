import { TransactionType } from "./transaction";

export interface DashboardSummary {
  total_products: number;
  active_products: number;
  inactive_products: number;

  total_warehouses: number;
  active_warehouses: number;

  total_inventory_units: number;
  inventory_value: number;

  low_stock_items: number;
  out_of_stock_items: number;

  reserved_units: number;

  transactions_today: number;
}

export interface InventoryHealth {
  healthy_products: number;
  low_stock_products: number;
  out_of_stock_products: number;
}

export interface WarehouseSummary {
  warehouse_id: number;
  warehouse_name: string;

  total_products: number;
  total_units: number;

  inventory_value: number;
}

export interface RecentTransaction {
  transaction_id: number;

  product_name: string;
  warehouse_name: string;

  transaction_type: TransactionType;

  display_name: string;
  direction: string;

  quantity: number;

  transaction_time: string;

  remarks?: string;
}

export interface LowStockProduct {
  product_id: number;
  product_name: string;

  warehouse_id: number;
  warehouse_name: string;

  available_quantity: number;
  reorder_level: number;

  shortage: number;
}

export interface TopMovingProduct {
  product_id: number;

  product_name: string;
  category: string;

  total_units_moved: number;
  transaction_count: number;
}

export interface DashboardAlert {
  severity: string;
  title: string;
  message: string;
}

export interface CategoryDistribution {
  category: string;

  total_products: number;
  total_units: number;

  inventory_value: number;
}

export interface TransactionTrend {
  date: string;

  transactions: number;
}

export interface Dashboard {
  summary: DashboardSummary;

  inventory_health: InventoryHealth;

  warehouse_summary: WarehouseSummary[];

  recent_transactions: RecentTransaction[];

  low_stock_products: LowStockProduct[];

  top_products: TopMovingProduct[];

  alerts: DashboardAlert[];

  category_distribution: CategoryDistribution[];

  transaction_trend: TransactionTrend[];
}