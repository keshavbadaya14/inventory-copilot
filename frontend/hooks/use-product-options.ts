"use client";

import { useQuery } from "@tanstack/react-query";

import { getProductOptions } from "@/services/product";

export function useProductOptions() {
  return useQuery({
    queryKey: ["product-options"],

    queryFn: getProductOptions,
  });
}