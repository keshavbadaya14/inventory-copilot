"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { LowStockTrend } from "@/types/analytics";

interface Props {
  data: LowStockTrend[];
}

export default function LowStockTrendChart({
  data,
}: Props) {
  const chartData = data.map((item) => ({
    ...item,
    date: new Date(item.date).toLocaleDateString(
      "en-IN",
      {
        day: "2-digit",
        month: "short",
      }
    ),
  }));

  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-6">
        <h2 className="text-lg font-semibold">
          Low Stock Trend
        </h2>

        <p className="text-sm text-muted-foreground">
          Track the number of products below their reorder level over time.
        </p>
      </div>

      <div className="h-[360px]">
        <ResponsiveContainer
          width="100%"
          height="100%"
        >
          <LineChart
            data={chartData}
            margin={{
              top: 10,
              right: 20,
              left: 0,
              bottom: 10,
            }}
          >
            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
            />

            <XAxis dataKey="date" />

            <YAxis allowDecimals={false} />

            <Tooltip
              formatter={(value) => [
                `${value} products`,
                "Low Stock Items",
              ]}
            />

            <Line
              type="monotone"
              dataKey="low_stock_items"
              name="Low Stock Items"
              stroke="#f97316"
              strokeWidth={3}
              dot={{ r: 4 }}
              activeDot={{ r: 7 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}