"use client";

import { Inventory } from "@/types/inventory";

import EditInventoryDialog from "./EditInventoryDialog";
import DeleteInventoryDialog from "./DeleteInventoryDialog";

interface Props {
  inventories: Inventory[];
}

export default function InventoryTable({
  inventories,
}: Props) {
  return (
    <div className="overflow-hidden rounded-lg border bg-white">
      <table className="w-full">
        <thead className="bg-muted/50">
          <tr className="text-left">
            <th className="px-4 py-3">Product</th>

            <th className="px-4 py-3">SKU</th>

            <th className="px-4 py-3">
              Category
            </th>

            <th className="px-4 py-3">
              Warehouse
            </th>

            <th className="px-4 py-3 text-center">
              Quantity
            </th>

            <th className="px-4 py-3 text-center">
              Reserved
            </th>

            <th className="px-4 py-3 text-center">
              Available
            </th>

            <th className="px-4 py-3 text-center">
              Actions
            </th>
          </tr>
        </thead>

        <tbody>
          {inventories.map((inventory) => (
            <tr
              key={inventory.id}
              className="border-t"
            >
              <td className="px-4 py-3 font-medium">
                {inventory.product_name}
              </td>

              <td className="px-4 py-3">
                {inventory.sku}
              </td>

              <td className="px-4 py-3">
                {inventory.category}
              </td>

              <td className="px-4 py-3">
                {inventory.warehouse_name}
              </td>

              <td className="px-4 py-3 text-center">
                {inventory.quantity}
              </td>

              <td className="px-4 py-3 text-center">
                {inventory.reserved_quantity}
              </td>

              <td className="px-4 py-3 text-center">
                <span
                  className={`rounded-full px-2 py-1 text-xs font-medium ${
                    inventory.available_quantity > 0
                      ? "bg-green-100 text-green-700"
                      : "bg-red-100 text-red-700"
                  }`}
                >
                  {inventory.available_quantity}
                </span>
              </td>

              <td className="px-4 py-3">
                <div className="flex justify-center gap-2">
                  <EditInventoryDialog
                    inventory={inventory}
                  />

                  <DeleteInventoryDialog
                    inventory={inventory}
                  />
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}