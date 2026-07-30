"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { deleteWarehouse } from "@/services/warehouse";

export function useDeleteWarehouse() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteWarehouse,

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["warehouses"],
      });
    },
  });
}