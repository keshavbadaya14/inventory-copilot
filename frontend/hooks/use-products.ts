"use client";

import { useQuery } from "@tanstack/react-query";
import { getProducts } from "@/services/product";


interface ProductFilters {
  page: number;
  search: string;
  category?: string;
  isActive?: boolean;
  sort?: string;
}

export function useProducts(filters: ProductFilters) {
  return useQuery({
    queryKey: ["products", filters],
    queryFn: () => getProducts(filters),
  });
}