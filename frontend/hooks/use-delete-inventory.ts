"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { deleteInventory } from "@/services/inventory";

export function useDeleteInventory() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteInventory,

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["inventory"],
      });
    },
  });
}