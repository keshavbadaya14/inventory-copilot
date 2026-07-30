"use client";

import { ArrowDown, ArrowUp } from "lucide-react";

import { Badge } from "@/components/ui/badge";

import { RecentTransaction } from "@/types/dashboard";

interface Props {
  transactions: RecentTransaction[];
}

export default function RecentTransactionsTable({
  transactions,
}: Props) {
  function getBadgeVariant(
    type: string,
  ):
    | "default"
    | "secondary"
    | "destructive"
    | "outline" {
    switch (type) {
      case "PURCHASE":
      case "INITIAL_STOCK":
      case "RETURN":
      case "TRANSFER_IN":
        return "default";

      case "SALE":
      case "TRANSFER_OUT":
        return "secondary";

      case "DAMAGE":
        return "destructive";

      default:
        return "outline";
    }
  }

  return (
    <div className="rounded-xl border bg-white shadow-sm">
      <div className="border-b p-6">
        <h2 className="text-lg font-semibold">
          Recent Transactions
        </h2>

        <p className="text-sm text-muted-foreground">
          Latest inventory movements.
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

              <th className="px-4 py-3">
                Type
              </th>

              <th className="px-4 py-3 text-center">
                Qty
              </th>

              <th className="px-4 py-3">
                Time
              </th>

              <th className="px-4 py-3">
                Remarks
              </th>
            </tr>
          </thead>

          <tbody>
            {transactions.map(
              (transaction) => (
                <tr
                  key={
                    transaction.transaction_id
                  }
                  className="border-t"
                >
                  <td className="px-4 py-3 font-medium">
                    {
                      transaction.product_name
                    }
                  </td>

                  <td className="px-4 py-3">
                    {
                      transaction.warehouse_name
                    }
                  </td>

                  <td className="px-4 py-3">
                    <Badge
                      variant={getBadgeVariant(
                        transaction.transaction_type,
                      )}
                    >
                      {
                        transaction.display_name
                      }
                    </Badge>
                  </td>

                  <td className="px-4 py-3 text-center">
                    <div className="flex items-center justify-center gap-1">
                      {transaction.direction ===
                      "IN" ? (
                        <ArrowUp className="h-4 w-4 text-green-600" />
                      ) : (
                        <ArrowDown className="h-4 w-4 text-red-600" />
                      )}

                      <span
                        className={
                          transaction.direction ===
                          "IN"
                            ? "font-medium text-green-600"
                            : "font-medium text-red-600"
                        }
                      >
                        {transaction.direction ===
                        "IN"
                          ? "+"
                          : "-"}
                        {transaction.quantity}
                      </span>
                    </div>
                  </td>

                  <td className="px-4 py-3 text-sm text-muted-foreground">
                    {new Date(
                      transaction.transaction_time,
                    ).toLocaleString()}
                  </td>

                  <td className="max-w-xs truncate px-4 py-3 text-sm text-muted-foreground">
                    {transaction.remarks ??
                      "—"}
                  </td>
                </tr>
              ),
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}