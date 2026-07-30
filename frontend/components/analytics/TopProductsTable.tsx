"use client";

import {
  ArrowTrendingUpIcon,
} from "@heroicons/react/24/outline";

import { TopProductAnalytics } from "@/types/analytics";

interface Props {
  data: TopProductAnalytics[];
}

export default function TopProductsTable({
  data,
}: Props) {
  return (
    <div className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">
            Top Moving Products
          </h2>

          <p className="text-sm text-muted-foreground">
            Products with the highest inventory movement.
          </p>
        </div>

        <ArrowTrendingUpIcon className="h-6 w-6 text-green-600" />
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b bg-gray-50">
              <th className="px-4 py-3 text-left font-semibold">
                Product
              </th>

              <th className="px-4 py-3 text-left font-semibold">
                Category
              </th>

              <th className="px-4 py-3 text-center font-semibold">
                Units Moved
              </th>

              <th className="px-4 py-3 text-center font-semibold">
                Transactions
              </th>
            </tr>
          </thead>

          <tbody>
            {data.map((product) => (
              <tr
                key={product.product_id}
                className="border-b transition-colors hover:bg-gray-50"
              >
                <td className="px-4 py-4 font-medium">
                  {product.product_name}
                </td>

                <td className="px-4 py-4">
                  <span className="rounded-full bg-blue-100 px-3 py-1 text-xs font-medium text-blue-700">
                    {product.category}
                  </span>
                </td>

                <td className="px-4 py-4 text-center font-semibold text-green-600">
                  {product.units_moved.toLocaleString()}
                </td>

                <td className="px-4 py-4 text-center">
                  {product.transaction_count}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {data.length === 0 && (
          <div className="py-10 text-center text-sm text-muted-foreground">
            No product movement available.
          </div>
        )}
      </div>
    </div>
  );
}