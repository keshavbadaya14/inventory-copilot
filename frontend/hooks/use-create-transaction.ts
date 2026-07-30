"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { createTransaction } from "@/services/transaction";

import { CreateTransactionForm } from "@/schemas/transaction";

export function useCreateTransaction() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (
      transaction: CreateTransactionForm
    ) => createTransaction(transaction),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["transactions"],
      });

      queryClient.invalidateQueries({
        queryKey: ["inventory"],
      });
    },
  });
}