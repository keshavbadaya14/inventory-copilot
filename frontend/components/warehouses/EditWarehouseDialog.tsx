"use client";

import { useEffect, useState } from "react";

import { Warehouse } from "@/types/warehouse";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

import { Button } from "@/components/ui/button";

import WarehouseForm from "./WarehouseForm";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  createWarehouseSchema,
  CreateWarehouseForm,
} from "@/schemas/warehouse";

import { useUpdateWarehouse } from "@/hooks/use-update-warehouse";

import { toast } from "sonner";

interface Props {
  warehouse: Warehouse;
}

export default function EditWarehouseDialog({
  warehouse,
}: Props) {
  const [open, setOpen] = useState(false);

  const updateWarehouseMutation = useUpdateWarehouse();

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

  useEffect(() => {
    if (!open) return;

    form.reset({
      code: warehouse.code,
      name: warehouse.name,
      city: warehouse.city,
      state: warehouse.state,
      country: warehouse.country,
      address: warehouse.address,
      is_active: warehouse.is_active,
    });
  }, [open, warehouse, form]);

  async function onSubmit(data: CreateWarehouseForm) {
    try {
      await updateWarehouseMutation.mutateAsync({
        id: warehouse.id,
        warehouse: data,
      });

      toast.success("Warehouse updated successfully.");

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
            Edit Warehouse
          </DialogTitle>
        </DialogHeader>

        <WarehouseForm
          form={form}
          onSubmit={onSubmit}
          submitLabel="Save Changes"
          isSubmitting={updateWarehouseMutation.isPending}
          onCancel={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}