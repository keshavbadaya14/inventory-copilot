export interface AnalyticsSummary {
  total_inventory_value: number;

  total_inventory_units: number;

  total_purchase_units: number;

  total_sales_units: number;

  net_inventory_change: number;

  average_inventory_value: number;
}

export interface InventoryValueTrend {
  date: string;

  inventory_value: number;
}

export interface PurchaseSalesTrend {
  date: string;

  purchases: number;

  sales: number;
}

export interface WarehouseAnalytics {
  warehouse_id: number;

  warehouse_name: string;

  total_products: number;

  total_units: number;

  inventory_value: number;
}

export interface CategoryAnalytics {
  category: string;

  total_products: number;

  total_units: number;

  inventory_value: number;
}

export interface TopProductAnalytics {
  product_id: number;

  product_name: string;

  category: string;

  units_moved: number;

  transaction_count: number;
}

export interface LowStockTrend {
  date: string;

  low_stock_items: number;
}

export interface AnalyticsResponse {
  summary: AnalyticsSummary;

  inventory_value_trend: InventoryValueTrend[];

  purchase_sales_trend: PurchaseSalesTrend[];

  warehouse_analytics: WarehouseAnalytics[];

  category_analytics: CategoryAnalytics[];

  top_products: TopProductAnalytics[];

  low_stock_trend: LowStockTrend[];
}