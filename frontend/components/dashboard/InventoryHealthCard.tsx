"use client";

import { InventoryHealth } from "@/types/dashboard";

import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
} from "lucide-react";

interface Props {
  health: InventoryHealth;
}

export default function InventoryHealthCard({
  health,
}: Props) {
  const total =
    health.healthy_products +
    health.low_stock_products +
    health.out_of_stock_products;

  const healthyPercentage =
    total === 0
      ? 0
      : (health.healthy_products / total) * 100;

  const lowStockPercentage =
    total === 0
      ? 0
      : (health.low_stock_products / total) * 100;

  const outOfStockPercentage =
    total === 0
      ? 0
      : (health.out_of_stock_products / total) * 100;

  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-lg font-semibold">
          Inventory Health
        </h2>

        <p className="text-sm text-muted-foreground">
          Overview of inventory availability across all products.
        </p>
      </div>

      <div className="space-y-6">
        {/* Healthy */}
        <HealthRow
          icon={
            <CheckCircle2 className="h-5 w-5 text-green-600" />
          }
          title="Healthy Products"
          value={health.healthy_products}
          percentage={healthyPercentage}
          barColor="bg-green-500"
        />

        {/* Low Stock */}
        <HealthRow
          icon={
            <AlertTriangle className="h-5 w-5 text-yellow-600" />
          }
          title="Low Stock"
          value={health.low_stock_products}
          percentage={lowStockPercentage}
          barColor="bg-yellow-500"
        />

        {/* Out of Stock */}
        <HealthRow
          icon={
            <XCircle className="h-5 w-5 text-red-600" />
          }
          title="Out of Stock"
          value={health.out_of_stock_products}
          percentage={outOfStockPercentage}
          barColor="bg-red-500"
        />
      </div>
    </div>
  );
}

interface HealthRowProps {
  icon: React.ReactNode;
  title: string;
  value: number;
  percentage: number;
  barColor: string;
}

function HealthRow({
  icon,
  title,
  value,
  percentage,
  barColor,
}: HealthRowProps) {
  return (
    <div>
      <div className="mb-2 flex items-center justify-between">
        <div className="flex items-center gap-3">
          {icon}

          <div>
            <p className="text-sm font-medium">
              {title}
            </p>

            <p className="text-xs text-muted-foreground">
              {percentage.toFixed(1)}%
            </p>
          </div>
        </div>

        <span className="text-lg font-bold">
          {value}
        </span>
      </div>

      <div className="h-2 overflow-hidden rounded-full bg-muted">
        <div
          className={`${barColor} h-full rounded-full transition-all duration-500`}
          style={{
            width: `${percentage}%`,
          }}
        />
      </div>
    </div>
  );
}