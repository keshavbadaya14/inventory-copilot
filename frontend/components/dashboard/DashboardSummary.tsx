"use client";

import { DashboardSummary as DashboardSummaryType } from "@/types/dashboard";

interface Props {
  summary: DashboardSummaryType;
}

export default function DashboardSummary({
  summary,
}: Props) {
  const cards = [
    {
      title: "Total Products",
      value: summary.total_products,
      color: "text-blue-600",
    },
    {
      title: "Active Products",
      value: summary.active_products,
      color: "text-green-600",
    },
    {
      title: "Warehouses",
      value: summary.total_warehouses,
      color: "text-purple-600",
    },
    {
      title: "Inventory Units",
      value: summary.total_inventory_units,
      color: "text-sky-600",
    },
    {
      title: "Inventory Value",
      value: `₹${summary.inventory_value.toLocaleString()}`,
      color: "text-emerald-600",
    },
    {
      title: "Reserved Units",
      value: summary.reserved_units,
      color: "text-amber-600",
    },
    {
      title: "Low Stock",
      value: summary.low_stock_items,
      color: "text-orange-600",
    },
    {
      title: "Out of Stock",
      value: summary.out_of_stock_items,
      color: "text-red-600",
    },
    {
      title: "Transactions Today",
      value: summary.transactions_today,
      color: "text-indigo-600",
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      {cards.map((card) => (
        <div
          key={card.title}
          className="rounded-xl border bg-white p-5 shadow-sm"
        >
          <p className="text-sm text-muted-foreground">
            {card.title}
          </p>

          <h2
            className={`mt-2 text-3xl font-bold ${card.color}`}
          >
            {card.value}
          </h2>
        </div>
      ))}
    </div>
  );
}