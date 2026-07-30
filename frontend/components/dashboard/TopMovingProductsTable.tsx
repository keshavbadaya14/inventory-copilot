"use client";

import { TrendingUp } from "lucide-react";

import { TopMovingProduct } from "@/types/dashboard";

interface Props {
  products: TopMovingProduct[];
}

export default function TopMovingProductsTable({
  products,
}: Props) {
  return (
    <div className="rounded-xl border bg-white shadow-sm">
      <div className="border-b p-6">
        <div className="flex items-center gap-2">
          <TrendingUp className="h-5 w-5 text-green-600" />

          <h2 className="text-lg font-semibold">
            Top Moving Products
          </h2>
        </div>

        <p className="mt-1 text-sm text-muted-foreground">
          Products with the highest inventory movement.
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-muted/50">
            <tr className="text-left">
              <th className="px-4 py-3">
                Rank
              </th>

              <th className="px-4 py-3">
                Product
              </th>

              <th className="px-4 py-3">
                Category
              </th>

              <th className="px-4 py-3 text-center">
                Units Moved
              </th>

              <th className="px-4 py-3 text-center">
                Transactions
              </th>
            </tr>
          </thead>

          <tbody>
            {products.map((product, index) => (
              <tr
                key={product.product_id}
                className="border-t"
              >
                <td className="px-4 py-3">
                  <span className="flex h-8 w-8 items-center justify-center rounded-full bg-blue-100 text-sm font-semibold text-blue-700">
                    #{index + 1}
                  </span>
                </td>

                <td className="px-4 py-3 font-medium">
                  {product.product_name}
                </td>

                <td className="px-4 py-3">
                  <span className="rounded-full bg-gray-100 px-3 py-1 text-xs font-medium">
                    {product.category}
                  </span>
                </td>

                <td className="px-4 py-3 text-center font-semibold text-green-600">
                  {product.total_units_moved.toLocaleString()}
                </td>

                <td className="px-4 py-3 text-center">
                  {product.transaction_count}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {products.length === 0 && (
          <div className="py-10 text-center">
            <p className="text-sm text-muted-foreground">
              No transaction data available yet.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}