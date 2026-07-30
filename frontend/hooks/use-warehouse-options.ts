"use client";

import { useQuery } from "@tanstack/react-query";

import { getWarehouseOptions } from "@/services/warehouse";

export function useWarehouseOptions() {
  return useQuery({
    queryKey: ["warehouse-options"],

    queryFn: getWarehouseOptions,
  });
}