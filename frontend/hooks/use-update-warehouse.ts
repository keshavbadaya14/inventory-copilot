"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { updateWarehouse } from "@/services/warehouse";
import { CreateWarehouseForm } from "@/schemas/warehouse";

export function useUpdateWarehouse() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      warehouse,
    }: {
      id: number;
      warehouse: CreateWarehouseForm;
    }) =>
      updateWarehouse(id, warehouse),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["warehouses"],
      });
    },
  });
}