"use client";

import { Product } from "@/types/product";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";

import { useToggleProductStatus } from "@/hooks/use-toggle-product-status";

interface Props {
  product: Product;
}

export default function ToggleStatusButton({
  product,
}: Props) {
  const mutation = useToggleProductStatus();

  async function handleToggle() {
    try {
      await mutation.mutateAsync(product.id);

      toast.success(
        product.is_active
          ? "Product deactivated."
          : "Product activated."
      );
    } catch (error) {
      toast.error(
        error instanceof Error
          ? error.message
          : "Something went wrong."
      );
    }
  }

  return (
    <Button
      size="sm"
      variant="secondary"
      disabled={mutation.isPending}
      onClick={handleToggle}
    >
      {product.is_active
        ? "Deactivate"
        : "Activate"}
    </Button>
  );
}