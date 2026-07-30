"use client";

import { UseFormReturn } from "react-hook-form";
import { InventoryOption } from "@/types/common";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import { SelectOption } from "@/types/common";

import {
  CreateTransactionForm,
} from "@/schemas/transaction";

interface Props {
  form: UseFormReturn<CreateTransactionForm>;

  inventory: InventoryOption[];

  onSubmit: (
    data: CreateTransactionForm
  ) => void;

  submitLabel: string;

  isSubmitting: boolean;

  onCancel: () => void;
}

const transactionTypes = [
  "INITIAL_STOCK",
  "PURCHASE",
  "SALE",
  "RETURN",
  "DAMAGE",
  "ADJUSTMENT",
  "TRANSFER_IN",
  "TRANSFER_OUT",
] as const;

export default function TransactionForm({
  form,
  inventory,
  onSubmit,
  submitLabel,
  isSubmitting,
  onCancel,
}: Props) {
  return (
    <form
      className="space-y-5"
      onSubmit={form.handleSubmit(onSubmit)}
    >
      {/* Inventory */}

      <div>
        <label className="mb-2 block text-sm font-medium">
          Inventory
        </label>

        <Select
          value={
            form.watch("inventory_id")
              ? String(
                  form.watch("inventory_id")
                )
              : ""
          }
          onValueChange={(value) =>
            form.setValue(
              "inventory_id",
              Number(value)
            )
          }
        >
          <SelectTrigger>
            <SelectValue placeholder="Select Inventory" />
          </SelectTrigger>

          <SelectContent>
            {inventory.map((item) => (
              <SelectItem
                key={item.id}
                value={String(item.id)}
              >
                {item.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        {form.formState.errors
          .inventory_id && (
          <p className="mt-1 text-sm text-red-500">
            {
              form.formState.errors
                .inventory_id.message
            }
          </p>
        )}
      </div>

      {/* Transaction Type */}

      <div>
        <label className="mb-2 block text-sm font-medium">
          Transaction Type
        </label>

        <Select
          value={form.watch(
            "transaction_type"
          )}
          onValueChange={(value) =>
            form.setValue(
              "transaction_type",
              value as CreateTransactionForm["transaction_type"]
            )
          }
        >
          <SelectTrigger>
            <SelectValue placeholder="Select Type" />
          </SelectTrigger>

          <SelectContent>
            {transactionTypes.map((type) => (
              <SelectItem
                key={type}
                value={type}
              >
                {type.replaceAll("_", " ")}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        {form.formState.errors
          .transaction_type && (
          <p className="mt-1 text-sm text-red-500">
            {
              form.formState.errors
                .transaction_type.message
            }
          </p>
        )}
      </div>

      {/* Quantity */}

      <div>
        <label className="mb-2 block text-sm font-medium">
          Quantity
        </label>

        <Input
          type="number"
          {...form.register("quantity", {
            valueAsNumber: true,
          })}
        />

        {form.formState.errors
          .quantity && (
          <p className="mt-1 text-sm text-red-500">
            {
              form.formState.errors
                .quantity.message
            }
          </p>
        )}
      </div>

      {/* Remarks */}

      <div>
        <label className="mb-2 block text-sm font-medium">
          Remarks
        </label>

        <Textarea
          rows={4}
          placeholder="Optional remarks..."
          {...form.register("remarks")}
        />
      </div>

      {/* Buttons */}

      <div className="flex justify-end gap-3 pt-2">
        <Button
          type="button"
          variant="outline"
          onClick={onCancel}
        >
          Cancel
        </Button>

        <Button
          type="submit"
          disabled={isSubmitting}
        >
          {isSubmitting
            ? "Saving..."
            : submitLabel}
        </Button>
      </div>
    </form>
  );
}