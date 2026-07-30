"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { updateInventory } from "@/services/inventory";

import { UpdateInventoryForm } from "@/schemas/inventory";

export function useUpdateInventory() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      inventory,
    }: {
      id: number;
      inventory: UpdateInventoryForm;
    }) =>
      updateInventory(
        id,
        inventory
      ),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["inventory"],
      });
    },
  });
}