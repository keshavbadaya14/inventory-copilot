"use client";

import AnalyticsSummaryCards from "@/components/analytics/AnalyticsSummary";
import PurchaseSalesTrendChart from "@/components/analytics/PurchaseSalesTrendChart";
import WarehousePerformanceChart from "@/components/analytics/WarehousePerformanceChart";
import CategoryAnalyticsChart from "@/components/analytics/CategoryAnalyticsChart";
import TopProductsTable from "@/components/analytics/TopProductsTable";
import LowStockTrendChart from "@/components/analytics/LowStockTrendChart";

import AnalyticsSkeleton from "@/components/analytics/AnalyticsSkeleton";

import { useAnalytics } from "@/hooks/use-analytics";

export default function AnalyticsPage() {
  const {
    data,
    isLoading,
    error,
  } = useAnalytics();

  if (isLoading) {
    return <AnalyticsSkeleton />;
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border bg-white p-10 text-center shadow-sm">
        <h2 className="text-xl font-semibold text-red-600">
          Failed to load analytics
        </h2>

        <p className="mt-2 text-muted-foreground">
          Please try refreshing the page.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight">
          Analytics
        </h1>

        <p className="mt-2 text-muted-foreground">
          Monitor inventory performance, warehouse utilization,
          purchasing trends and product movement.
        </p>
      </div>

      {/* Summary */}
      <AnalyticsSummaryCards
        summary={data.summary}
      />

      {/* Purchase vs Sales */}
      <PurchaseSalesTrendChart
        data={data.purchase_sales_trend}
      />

      {/* Warehouse + Category */}
      <div className="grid gap-6 lg:grid-cols-2">
        <WarehousePerformanceChart
          data={data.warehouse_analytics}
        />

        <CategoryAnalyticsChart
          data={data.category_analytics}
        />
      </div>

      {/* Top Products */}
      <TopProductsTable
        data={data.top_products}
      />

      {/* Low Stock Trend */}
      <LowStockTrendChart
        data={data.low_stock_trend}
      />
    </div>
  );
}