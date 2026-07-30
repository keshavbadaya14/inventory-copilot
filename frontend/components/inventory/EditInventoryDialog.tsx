"use client";

import { useEffect, useState } from "react";

import { Inventory } from "@/types/inventory";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

import { Button } from "@/components/ui/button";

import InventoryForm from "./InventoryForm";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  updateInventorySchema,
  UpdateInventoryForm,
} from "@/schemas/inventory";

import { useUpdateInventory } from "@/hooks/use-update-inventory";

import { useProductOptions } from "@/hooks/use-product-options";
import { useWarehouseOptions } from "@/hooks/use-warehouse-options";

import { toast } from "sonner";

interface Props {
  inventory: Inventory;
}

export default function EditInventoryDialog({
  inventory,
}: Props) {
  const [open, setOpen] = useState(false);

  const updateInventoryMutation =
    useUpdateInventory();

  const { data: products = [] } =
    useProductOptions();

  const { data: warehouses = [] } =
    useWarehouseOptions();

  const form = useForm<UpdateInventoryForm>({
    resolver: zodResolver(
      updateInventorySchema
    ),

    defaultValues: {
      quantity: 0,
      reserved_quantity: 0,
    },
  });

  useEffect(() => {
    if (!open) return;

    form.reset({
      quantity: inventory.quantity,
      reserved_quantity:
        inventory.reserved_quantity,
    });
  }, [open, inventory, form]);

  async function onSubmit(
    data: UpdateInventoryForm
  ) {
    try {
      await updateInventoryMutation.mutateAsync({
        id: inventory.id,
        inventory: data,
      });

      toast.success(
        "Inventory updated successfully."
      );

      setOpen(false);
    } catch (error) {
      toast.error(
        error instanceof Error
          ? error.message
          : "Something went wrong."
      );
    }
  }

  return (
    <Dialog
      open={open}
      onOpenChange={setOpen}
    >
      <DialogTrigger asChild>
        <Button
          size="sm"
          variant="outline"
        >
          Edit
        </Button>
      </DialogTrigger>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>
            Edit Inventory
          </DialogTitle>
        </DialogHeader>

        <InventoryForm
          form={
            form as any
          }
          products={products}
          warehouses={warehouses}
          onSubmit={
            onSubmit as any
          }
          submitLabel="Save Changes"
          isSubmitting={
            updateInventoryMutation.isPending
          }
          onCancel={() =>
            setOpen(false)
          }
          disableProduct
          disableWarehouse
        />
      </DialogContent>
    </Dialog>
  );
}