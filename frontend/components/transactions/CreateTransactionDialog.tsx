"use client";

import { useState } from "react";

import { toast } from "sonner";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  createTransactionSchema,
  CreateTransactionForm,
} from "@/schemas/transaction";

import { useCreateTransaction } from "@/hooks/use-create-transaction";
import { useInventoryOptions } from "@/hooks/use-inventory-options";

import TransactionForm from "./TransactionForm";

import { Button } from "@/components/ui/button";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

export default function CreateTransactionDialog() {
  const [open, setOpen] = useState(false);

  const form = useForm<CreateTransactionForm>({
    resolver: zodResolver(createTransactionSchema),

    defaultValues: {
      inventory_id: 0,
      transaction_type: "PURCHASE",
      quantity: 1,
      remarks: "",
    },
  });

  const createTransactionMutation =
    useCreateTransaction();

  const { data: inventory = [] } =
    useInventoryOptions();

  async function onSubmit(
    data: CreateTransactionForm
  ) {
    try {
      await createTransactionMutation.mutateAsync(
        data
      );

      toast.success(
        "Transaction created successfully."
      );

      form.reset({
        inventory_id: 0,
        transaction_type: "PURCHASE",
        quantity: 1,
        remarks: "",
      });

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
        <Button>
          + Add Transaction
        </Button>
      </DialogTrigger>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>
            Create Transaction
          </DialogTitle>
        </DialogHeader>

        <TransactionForm
          form={form}
          inventory={inventory}
          onSubmit={onSubmit}
          submitLabel="Create Transaction"
          isSubmitting={
            createTransactionMutation.isPending
          }
          onCancel={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}