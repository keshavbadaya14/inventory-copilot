"use client";

import { useDashboard } from "@/hooks/use-dashboard";

import DashboardSummary from "@/components/dashboard/DashboardSummary";
import InventoryHealthCard from "@/components/dashboard/InventoryHealthCard";
import TransactionTrendChart from "@/components/dashboard/TransactionTrendChart";
import CategoryDistributionChart from "@/components/dashboard/CategoryDistributionChart";
import WarehouseSummaryTable from "@/components/dashboard/WarehouseSummaryTable";
import RecentTransactionsTable from "@/components/dashboard/RecentTransactionsTable";
import LowStockProductsTable from "@/components/dashboard/LowStockProductsTable";
import TopMovingProductsTable from "@/components/dashboard/TopMovingProductsTable";
import DashboardAlerts from "@/components/dashboard/DashboardAlerts";

import ErrorState from "@/components/common/ErrorState";
import DashboardSkeleton from "@/components/dashboard/DashboardSkeleton";

export default function DashboardPage() {
  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
  } = useDashboard();

  if (isLoading) {
    return <DashboardSkeleton />;
  }

  if (isError || !data) {
    return (
      <ErrorState
        message={
          error instanceof Error
            ? error.message
            : undefined
        }
        onRetry={refetch}
      />
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">
          Dashboard
        </h1>

        <p className="mt-1 text-muted-foreground">
          Monitor inventory health,
          warehouse performance, and
          recent activity.
        </p>
      </div>

      {/* Summary Cards */}
      <DashboardSummary
        summary={data.summary}
      />

      {/* Health + Trend */}
      <div className="grid gap-6 xl:grid-cols-3">
        <div className="xl:col-span-1">
          <InventoryHealthCard
            health={
              data.inventory_health
            }
          />
        </div>

        <div className="xl:col-span-2">
          <TransactionTrendChart
            data={
              data.transaction_trend
            }
          />
        </div>
      </div>

      {/* Category + Warehouses */}
      <div className="grid gap-6 xl:grid-cols-2">
        <CategoryDistributionChart
          data={
            data.category_distribution
          }
        />

        <WarehouseSummaryTable
          warehouses={
            data.warehouse_summary
          }
        />
      </div>

      {/* Recent Transactions */}
      <RecentTransactionsTable
        transactions={
          data.recent_transactions
        }
      />

      {/* Low Stock */}
      <LowStockProductsTable
        products={
          data.low_stock_products
        }
      />

      {/* Top Moving */}
      <TopMovingProductsTable
        products={data.top_products}
      />

      {/* Alerts */}
      <DashboardAlerts
        alerts={data.alerts}
      />
    </div>
  );
}