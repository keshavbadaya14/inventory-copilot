"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";

import { useCreateWarehouse } from "@/hooks/use-create-warehouse";
import { toast } from "sonner";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  createWarehouseSchema,
  CreateWarehouseForm,
} from "@/schemas/warehouse";

import WarehouseForm from "@/components/warehouses/WarehouseForm";

export default function CreateWarehouseDialog() {
  const [open, setOpen] = useState(false);

  const form = useForm<CreateWarehouseForm>({
    resolver: zodResolver(createWarehouseSchema),

    defaultValues: {
      code: "",
      name: "",
      city: "",
      state: "",
      country: "",
      address: "",
      is_active: true,
    },
  });

  const createWarehouseMutation = useCreateWarehouse();

  const onSubmit = async (data: CreateWarehouseForm) => {
    try {
      await createWarehouseMutation.mutateAsync(data);

      toast.success(`${data.name} created successfully.`);

      form.reset();

      setOpen(false);
    } catch (error) {
      toast.error(
        error instanceof Error
          ? error.message
          : "Something went wrong."
      );
    }
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>+ Add Warehouse</Button>
      </DialogTrigger>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>Create Warehouse</DialogTitle>
        </DialogHeader>

        <WarehouseForm
          form={form}
          onSubmit={onSubmit}
          submitLabel="Create Warehouse"
          isSubmitting={createWarehouseMutation.isPending}
          onCancel={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}