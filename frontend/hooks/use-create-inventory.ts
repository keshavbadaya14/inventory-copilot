"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { createInventory } from "@/services/inventory";
import { CreateInventoryForm } from "@/schemas/inventory";

export function useCreateInventory() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (
      inventory: CreateInventoryForm
    ) => createInventory(inventory),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["inventory"],
      });
    },
  });
}