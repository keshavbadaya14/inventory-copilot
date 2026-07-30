"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { updateWarehouseStatus } from "@/services/warehouse";

export function useToggleWarehouse() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      is_active,
    }: {
      id: number;
      is_active: boolean;
    }) =>
      updateWarehouseStatus(
        id,
        is_active,
      ),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["warehouses"],
      });
    },
  });
}