"use client";

import { useState } from "react";

import { Inventory } from "@/types/inventory";

import { useDeleteInventory } from "@/hooks/use-delete-inventory";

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
  inventory: Inventory;
}

export default function DeleteInventoryDialog({
  inventory,
}: Props) {
  const [open, setOpen] = useState(false);

  const deleteMutation = useDeleteInventory();

  async function handleDelete() {
    try {
      await deleteMutation.mutateAsync(
        inventory.id
      );

      toast.success(
        "Inventory deleted successfully."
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
            Delete Inventory
          </DialogTitle>

          <DialogDescription>
            Are you sure you want to delete
            this inventory record?
            <br />
            <strong>
              {inventory.product_name}
            </strong>
            {" • "}
            <strong>
              {inventory.warehouse_name}
            </strong>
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