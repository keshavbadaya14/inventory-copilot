"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createWarehouse } from "@/services/warehouse";

export function useCreateWarehouse() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: createWarehouse,

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["warehouses"],
      });
    },
  });
}