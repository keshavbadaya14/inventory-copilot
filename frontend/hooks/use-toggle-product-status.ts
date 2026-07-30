"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { toggleProductStatus } from "@/services/product";

export function useToggleProductStatus() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: toggleProductStatus,

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["products"],
      });

      queryClient.invalidateQueries({
        queryKey: ["categories"],
      });
    },
  });
}