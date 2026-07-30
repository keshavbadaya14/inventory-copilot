"use client";

import { UseFormReturn } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

import { SelectOption } from "@/types/common";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import { CreateInventoryForm } from "@/schemas/inventory";

import { Product } from "@/types/product";

import { Warehouse } from "@/types/warehouse";

interface InventoryFormProps {
  form: UseFormReturn<CreateInventoryForm>;

  products: SelectOption[];

  warehouses: SelectOption[];

  onSubmit: (data: CreateInventoryForm) => void;

  submitLabel: string;

  isSubmitting: boolean;

  onCancel: () => void;

  disableProduct?: boolean;

  disableWarehouse?: boolean;
}

export default function InventoryForm({
  form,
  products,
  warehouses,
  onSubmit,
  submitLabel,
  isSubmitting,
  onCancel,
  disableProduct = false,
  disableWarehouse = false,
}: InventoryFormProps) {
  return (
    <form
      className="space-y-5"
      onSubmit={form.handleSubmit(onSubmit)}
    >
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="mb-2 block text-sm font-medium">
            Product
          </label>

          <Select
            disabled={disableProduct}
            value={
              form.watch("product_id")
                ? String(form.watch("product_id"))
                : ""
            }
            onValueChange={(value) =>
              form.setValue(
                "product_id",
                Number(value)
              )
            }
          >
            <SelectTrigger>
              <SelectValue placeholder="Select Product" />
            </SelectTrigger>

            <SelectContent>
              {products.map((product) => (
                <SelectItem
                  key={product.id}
                  value={String(product.id)}
                >
                  {product.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          {form.formState.errors.product_id && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.product_id.message}
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Warehouse
          </label>

          <Select
            disabled={disableWarehouse}
            value={
              form.watch("warehouse_id")
                ? String(
                    form.watch("warehouse_id")
                  )
                : ""
            }
            onValueChange={(value) =>
              form.setValue(
                "warehouse_id",
                Number(value)
              )
            }
          >
            <SelectTrigger>
              <SelectValue placeholder="Select Warehouse" />
            </SelectTrigger>

            <SelectContent>
              {warehouses.map((warehouse) => (
                <SelectItem
                  key={warehouse.id}
                  value={String(warehouse.id)}
                >
                  {warehouse.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          {form.formState.errors.warehouse_id && (
            <p className="mt-1 text-sm text-red-500">
              {
                form.formState.errors
                  .warehouse_id.message
              }
            </p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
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

          {form.formState.errors.quantity && (
            <p className="mt-1 text-sm text-red-500">
              {
                form.formState.errors.quantity
                  .message
              }
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Reserved Quantity
          </label>

          <Input
            type="number"
            {...form.register(
              "reserved_quantity",
              {
                valueAsNumber: true,
              }
            )}
          />

          {form.formState.errors
            .reserved_quantity && (
            <p className="mt-1 text-sm text-red-500">
              {
                form.formState.errors
                  .reserved_quantity.message
              }
            </p>
          )}
        </div>
      </div>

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