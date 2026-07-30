"use client";

import { useQuery } from "@tanstack/react-query";
import { getWarehouses } from "@/services/warehouse";

interface WarehouseFilters {
  page: number;
  search: string;
  city?: string;
  isActive?: boolean;
  sort?: string;
}

export function useWarehouses(
  filters: WarehouseFilters
) {
  return useQuery({
    queryKey: ["warehouses", filters],
    queryFn: () => getWarehouses(filters),
  });
}