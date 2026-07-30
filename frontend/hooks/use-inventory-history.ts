"use client";

import { useQuery } from "@tanstack/react-query";

import { getInventoryHistory } from "@/services/transaction";

export function useInventoryHistory(
  inventoryId: number
) {
  return useQuery({
    queryKey: [
      "inventory-history",
      inventoryId,
    ],

    queryFn: () =>
      getInventoryHistory(inventoryId),

    enabled: !!inventoryId,
  });
}