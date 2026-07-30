"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

import { updateProduct } from "@/services/product";

import { CreateProductForm } from "@/schemas/product";
export function useUpdateProduct() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      product,
    }: {
      id: number;
      product: CreateProductForm;
    }) => updateProduct(id, product),

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["products"],
      });
    },
  });
}