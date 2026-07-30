"use client";

import { useQuery } from "@tanstack/react-query";

import { getTransactions } from "@/services/transaction";
import { TransactionType } from "@/types/transaction";

interface TransactionFilters {
  page: number;
  search: string;
  transaction_type?: TransactionType;
  warehouse_id?: number;
  sort?: string;
}

export function useTransactions(
  filters: TransactionFilters
) {
  return useQuery({
    queryKey: ["transactions", filters],

    queryFn: () =>
      getTransactions(filters),
  });
}