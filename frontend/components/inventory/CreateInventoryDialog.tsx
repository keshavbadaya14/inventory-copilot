"use client";

import { useState } from "react";

import { toast } from "sonner";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  createInventorySchema,
  CreateInventoryForm,
} from "@/schemas/inventory";

import { useCreateInventory } from "@/hooks/use-create-inventory";

import { useProductOptions } from "@/hooks/use-product-options";
import { useWarehouseOptions } from "@/hooks/use-warehouse-options";

import InventoryForm from "./InventoryForm";

import { Button } from "@/components/ui/button";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

export default function CreateInventoryDialog() {
  const [open, setOpen] = useState(false);

  const form = useForm<CreateInventoryForm>({
    resolver: zodResolver(createInventorySchema),

    defaultValues: {
      product_id: 0,
      warehouse_id: 0,
      quantity: 0,
      reserved_quantity: 0,
    },
  });

  const createInventoryMutation = useCreateInventory();

  const { data: products = [] } = useProductOptions();

  const { data: warehouses = [] } = useWarehouseOptions();

  console.log(products);
  console.log(warehouses);

  async function onSubmit(data: CreateInventoryForm) {
    try {
      await createInventoryMutation.mutateAsync(data);

      toast.success("Inventory created successfully.");

      form.reset();

      setOpen(false);
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Something went wrong.",
      );
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>+ Add Inventory</Button>
      </DialogTrigger>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>Create Inventory</DialogTitle>
        </DialogHeader>

        <InventoryForm
          form={form}
          products={products}
          warehouses={warehouses}
          onSubmit={onSubmit}
          submitLabel="Create Inventory"
          isSubmitting={createInventoryMutation.isPending}
          onCancel={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}
