"use client";

import { WarehouseSummary } from "@/types/dashboard";

import { formatCurrency } from "@/lib/currency";

interface Props {
  warehouses: WarehouseSummary[];
}

export default function WarehouseSummaryTable({ warehouses }: Props) {
  return (
    <div className="rounded-xl border bg-white shadow-sm">
      <div className="border-b p-6">
        <h2 className="text-lg font-semibold">Warehouse Summary</h2>

        <p className="text-sm text-muted-foreground">
          Inventory distribution across all warehouses.
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-muted/50">
            <tr className="text-left">
              <th className="px-4 py-3">Warehouse</th>

              <th className="px-4 py-3 text-center">Products</th>

              <th className="px-4 py-3 text-center">Units</th>

              <th className="px-4 py-3 text-right">Inventory Value</th>
            </tr>
          </thead>

          <tbody>
            {warehouses.map((warehouse) => (
              <tr key={warehouse.warehouse_id} className="border-t">
                <td className="px-4 py-3 font-medium">
                  {warehouse.warehouse_name}
                </td>

                <td className="px-4 py-3 text-center">
                  {warehouse.total_products}
                </td>

                <td className="px-4 py-3 text-center">
                  {warehouse.total_units.toLocaleString()}
                </td>

                <td className="px-4 py-3 text-right font-semibold">
                  {formatCurrency(warehouse.inventory_value)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
