"use client";

import { Skeleton } from "@/components/ui/skeleton";

export default function TransactionTableSkeleton() {
  return (
    <div className="overflow-hidden rounded-lg border bg-white">
      <table className="w-full">
        <thead className="bg-muted/50">
          <tr>
            <th className="px-4 py-3 text-left">
              Product
            </th>

            <th className="px-4 py-3 text-left">
              SKU
            </th>

            <th className="px-4 py-3 text-left">
              Warehouse
            </th>

            <th className="px-4 py-3 text-center">
              Type
            </th>

            <th className="px-4 py-3 text-center">
              Quantity
            </th>

            <th className="px-4 py-3 text-left">
              Remarks
            </th>

            <th className="px-4 py-3 text-left">
              Created At
            </th>
          </tr>
        </thead>

        <tbody>
          {Array.from({ length: 8 }).map(
            (_, index) => (
              <tr
                key={index}
                className="border-t"
              >
                <td className="px-4 py-3">
                  <Skeleton className="h-5 w-40" />
                </td>

                <td className="px-4 py-3">
                  <Skeleton className="h-5 w-24" />
                </td>

                <td className="px-4 py-3">
                  <Skeleton className="h-5 w-40" />
                </td>

                <td className="px-4 py-3 text-center">
                  <Skeleton className="mx-auto h-6 w-28 rounded-full" />
                </td>

                <td className="px-4 py-3 text-center">
                  <Skeleton className="mx-auto h-5 w-12" />
                </td>

                <td className="px-4 py-3">
                  <Skeleton className="h-5 w-48" />
                </td>

                <td className="px-4 py-3">
                  <Skeleton className="h-5 w-36" />
                </td>
              </tr>
            )
          )}
        </tbody>
      </table>
    </div>
  );
}