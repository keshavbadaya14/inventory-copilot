"use client";

import { AlertTriangle } from "lucide-react";

import { LowStockProduct } from "@/types/dashboard";

interface Props {
  products: LowStockProduct[];
}

export default function LowStockProductsTable({
  products,
}: Props) {
  return (
    <div className="rounded-xl border bg-white shadow-sm">
      <div className="border-b p-6">
        <div className="flex items-center gap-2">
          <AlertTriangle className="h-5 w-5 text-amber-500" />

          <h2 className="text-lg font-semibold">
            Low Stock Products
          </h2>
        </div>

        <p className="mt-1 text-sm text-muted-foreground">
          Products that have fallen below their reorder level.
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-muted/50">
            <tr className="text-left">
              <th className="px-4 py-3">
                Product
              </th>

              <th className="px-4 py-3">
                Warehouse
              </th>

              <th className="px-4 py-3 text-center">
                Available
              </th>

              <th className="px-4 py-3 text-center">
                Reorder Level
              </th>

              <th className="px-4 py-3 text-center">
                Shortage
              </th>

              <th className="px-4 py-3 text-center">
                Status
              </th>
            </tr>
          </thead>

          <tbody>
            {products.map((product) => (
              <tr
                key={`${product.product_id}-${product.warehouse_id}`}
                className="border-t"
              >
                <td className="px-4 py-3 font-medium">
                  {product.product_name}
                </td>

                <td className="px-4 py-3">
                  {product.warehouse_name}
                </td>

                <td className="px-4 py-3 text-center">
                  {product.available_quantity}
                </td>

                <td className="px-4 py-3 text-center">
                  {product.reorder_level}
                </td>

                <td className="px-4 py-3 text-center font-semibold text-red-600">
                  {product.shortage}
                </td>

                <td className="px-4 py-3 text-center">
                  <span className="rounded-full bg-red-100 px-3 py-1 text-xs font-medium text-red-700">
                    Reorder Required
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {products.length === 0 && (
          <div className="py-10 text-center">
            <p className="text-sm text-muted-foreground">
              🎉 All products are sufficiently stocked.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}