"use client";

import { Button } from "@/components/ui/button";
import { toast } from "sonner";

import { Warehouse } from "@/types/warehouse";
import { useToggleWarehouse } from "@/hooks/use-toggle-warehouse";

interface Props {
  warehouse: Warehouse;
}

export default function ToggleWarehouseStatusButton({
  warehouse,
}: Props) {
  const mutation = useToggleWarehouse();

  async function handleToggle() {
    try {
      await mutation.mutateAsync({
        id: warehouse.id,
        is_active: !warehouse.is_active,
      });

      toast.success(
        warehouse.is_active
          ? "Warehouse deactivated."
          : "Warehouse activated."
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
      {mutation.isPending
        ? "Updating..."
        : warehouse.is_active
          ? "Deactivate"
          : "Activate"}
    </Button>
  );
}