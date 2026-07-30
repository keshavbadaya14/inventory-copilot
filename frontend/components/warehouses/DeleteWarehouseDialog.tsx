"use client";

import { useState } from "react";

import { Warehouse } from "@/types/warehouse";

import { useDeleteWarehouse } from "@/hooks/use-delete-warehouse";

import { toast } from "sonner";

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

import { Button } from "@/components/ui/button";

interface Props {
  warehouse: Warehouse;
}

export default function DeleteWarehouseDialog({
  warehouse,
}: Props) {
  const [open, setOpen] = useState(false);

  const deleteMutation = useDeleteWarehouse();

  async function handleDelete() {
    try {
      await deleteMutation.mutateAsync(
        warehouse.id
      );

      toast.success(
        "Warehouse deleted successfully."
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
          variant="destructive"
          size="sm"
        >
          Delete
        </Button>
      </DialogTrigger>

      <DialogContent>
        <DialogHeader>
          <DialogTitle>
            Delete Warehouse
          </DialogTitle>

          <DialogDescription>
            Are you sure you want to delete{" "}
            <strong>{warehouse.name}</strong>?
            <br />
            This action cannot be undone.
          </DialogDescription>
        </DialogHeader>

        <DialogFooter>
          <Button
            variant="outline"
            onClick={() => setOpen(false)}
          >
            Cancel
          </Button>

          <Button
            variant="destructive"
            onClick={handleDelete}
            disabled={deleteMutation.isPending}
          >
            {deleteMutation.isPending
              ? "Deleting..."
              : "Delete"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}