"use client";

import { InventoryTransaction } from "@/types/transaction";

interface Props {
  transactions: InventoryTransaction[];
}

import {
  getTransactionBadge,
  isOutgoing,
  formatTransactionType,
} from "@/lib/transaction";

export default function TransactionTable({ transactions }: Props) {
  return (
    <div className="overflow-hidden rounded-lg border bg-white">
      <table className="w-full">
        <thead className="bg-muted/50">
          <tr className="text-left">
            <th className="px-4 py-3">Product</th>

            <th className="px-4 py-3">SKU</th>

            <th className="px-4 py-3">Warehouse</th>

            <th className="px-4 py-3 text-center">Type</th>

            <th className="px-4 py-3 text-center">Quantity</th>

            <th className="px-4 py-3">Remarks</th>

            <th className="px-4 py-3">Created At</th>
          </tr>
        </thead>

        <tbody>
          {transactions.length === 0 ? (
            <tr>
              <td
                colSpan={7}
                className="py-8 text-center text-muted-foreground"
              >
                No transactions found.
              </td>
            </tr>
          ) : (
            transactions.map((transaction) => (
              <tr key={transaction.id} className="border-t">
                <td className="px-4 py-3 font-medium">
                  {transaction.product_name}
                </td>

                <td className="px-4 py-3">{transaction.sku}</td>

                <td className="px-4 py-3">{transaction.warehouse_name}</td>

                <td className="px-4 py-3 text-center">
                  <span
                    className={`rounded-full px-2 py-1 text-xs font-medium ${getTransactionBadge(
                      transaction.transaction_type,
                    )}`}
                  >
                    {formatTransactionType(transaction.transaction_type)}
                  </span>
                </td>

                <td className="px-4 py-3 text-center">
                  <span
                    className={`font-medium ${
                      isOutgoing(transaction.transaction_type)
                        ? "text-red-600"
                        : "text-green-600"
                    }`}
                  >
                    {isOutgoing(transaction.transaction_type) ? "-" : "+"}
                    {transaction.quantity}
                  </span>
                </td>

                <td className="px-4 py-3">{transaction.remarks || "-"}</td>

                <td className="px-4 py-3 whitespace-nowrap">
                  {new Date(transaction.created_at).toLocaleString("en-IN", {
                    day: "2-digit",
                    month: "short",
                    year: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
