"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { WarehouseAnalytics } from "@/types/analytics";
import { formatCurrency } from "@/lib/format";

interface Props {
  data: WarehouseAnalytics[];
}

export default function WarehousePerformanceChart({
  data,
}: Props) {
  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-lg font-semibold">
          Warehouse Performance
        </h2>

        <p className="text-sm text-muted-foreground">
          Inventory value across all warehouses.
        </p>
      </div>

      <div className="h-[420px]">
        <ResponsiveContainer
          width="100%"
          height="100%"
        >
          <BarChart
            data={data}
            layout="vertical"
            margin={{
              top: 10,
              right: 20,
              left: 40,
              bottom: 10,
            }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
            />

            <XAxis
              type="number"
              tickFormatter={(value) =>
                new Intl.NumberFormat("en-IN", {
                  notation: "compact",
                }).format(Number(value))
              }
            />

            <YAxis
              type="category"
              dataKey="warehouse_name"
              width={180}
            />

            <Tooltip
              formatter={(value) => [
                formatCurrency(Number(value)),
                "Inventory Value",
              ]}
            />

            <Bar
              dataKey="inventory_value"
              fill="#2563eb"
              radius={[0, 6, 6, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}