"use client";

import {
  PieChart,
  Pie,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

import { CategoryAnalytics } from "@/types/analytics";
import { formatCurrency } from "@/lib/format";

interface Props {
  data: CategoryAnalytics[];
}

const COLORS = [
  "#2563eb",
  "#22c55e",
  "#f97316",
  "#a855f7",
  "#ec4899",
  "#14b8a6",
  "#eab308",
  "#ef4444",
];

export default function CategoryAnalyticsChart({
  data,
}: Props) {
  const chartData = data.map((item, index) => ({
    ...item,
    fill: COLORS[index % COLORS.length],
  }));

  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-lg font-semibold">
          Category Analytics
        </h2>

        <p className="text-sm text-muted-foreground">
          Inventory value distribution across product categories.
        </p>
      </div>

      <div className="h-[360px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              dataKey="inventory_value"
              nameKey="category"
              innerRadius={70}
              outerRadius={110}
              paddingAngle={3}
            />

            <Tooltip
              formatter={(value) => [
                formatCurrency(Number(value)),
                "Inventory Value",
              ]}
            />

            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}