"use client";

import { useQuery } from "@tanstack/react-query";

import { getInventory } from "@/services/inventory";

interface InventoryFilters {
  page: number;
  search: string;
  product_id?: number;
  warehouse_id?: number;
  sort?: string;
}

export function useInventory(
  filters: InventoryFilters
) {
  return useQuery({
    queryKey: ["inventory", filters],

    queryFn: () => getInventory(filters),
  });
}