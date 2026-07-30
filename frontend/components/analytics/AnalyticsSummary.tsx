"use client";

import {
  BanknotesIcon,
  CubeIcon,
  ArrowDownCircleIcon,
  ArrowUpCircleIcon,
  ScaleIcon,
  CalculatorIcon,
} from "@heroicons/react/24/outline";

import { AnalyticsSummary } from "@/types/analytics";
import { formatCurrency } from "@/lib/format";

interface Props {
  summary: AnalyticsSummary;
}

export default function AnalyticsSummaryCards({
  summary,
}: Props) {
  const cards = [
    {
      title: "Inventory Value",
      value: formatCurrency(
        summary.total_inventory_value
      ),
      icon: BanknotesIcon,
      iconBg: "bg-green-100",
      iconColor: "text-green-600",
    },
    {
      title: "Inventory Units",
      value:
        summary.total_inventory_units.toLocaleString(),
      icon: CubeIcon,
      iconBg: "bg-blue-100",
      iconColor: "text-blue-600",
    },
    {
      title: "Purchase Units",
      value:
        summary.total_purchase_units.toLocaleString(),
      icon: ArrowDownCircleIcon,
      iconBg: "bg-emerald-100",
      iconColor: "text-emerald-600",
    },
    {
      title: "Sales Units",
      value:
        summary.total_sales_units.toLocaleString(),
      icon: ArrowUpCircleIcon,
      iconBg: "bg-red-100",
      iconColor: "text-red-600",
    },
    {
      title: "Net Inventory Change",
      value: `${
        summary.net_inventory_change >= 0
          ? "+"
          : ""
      }${summary.net_inventory_change.toLocaleString()}`,
      icon: ScaleIcon,
      iconBg:
        summary.net_inventory_change >= 0
          ? "bg-green-100"
          : "bg-red-100",
      iconColor:
        summary.net_inventory_change >= 0
          ? "text-green-600"
          : "text-red-600",
    },
    {
      title: "Average Inventory Value",
      value: formatCurrency(
        summary.average_inventory_value
      ),
      icon: CalculatorIcon,
      iconBg: "bg-purple-100",
      iconColor: "text-purple-600",
    },
  ];

  return (
    <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
      {cards.map((card) => {
        const Icon = card.icon;

        return (
          <div
            key={card.title}
            className="rounded-xl border bg-white p-6 shadow-sm transition-all duration-200 hover:-translate-y-1 hover:shadow-md"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">
                  {card.title}
                </p>

                <h2 className="mt-2 text-3xl font-bold">
                  {card.value}
                </h2>
              </div>

              <div
                className={`rounded-full p-3 ${card.iconBg}`}
              >
                <Icon
                  className={`h-7 w-7 ${card.iconColor}`}
                />
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}