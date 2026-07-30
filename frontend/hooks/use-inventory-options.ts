"use client";

import { useQuery } from "@tanstack/react-query";

import { getInventoryOptions } from "@/services/inventory";

export function useInventoryOptions() {
  return useQuery({
    queryKey: ["inventory-options"],

    queryFn: getInventoryOptions,
  });
}