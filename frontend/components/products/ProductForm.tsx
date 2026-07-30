"use client";

import { UseFormReturn } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

import { CreateProductForm } from "@/schemas/product";

interface ProductFormProps {
  form: UseFormReturn<CreateProductForm>;
  onSubmit: (data: CreateProductForm) => void;
  submitLabel: string;
  isSubmitting: boolean;
  onCancel: () => void;
}

export default function ProductForm({
  form,
  onSubmit,
  submitLabel,
  isSubmitting,
  onCancel,
}: ProductFormProps) {
  return (
    <form
      className="space-y-5"
      onSubmit={form.handleSubmit(onSubmit)}
    >
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="mb-2 block text-sm font-medium">
            SKU
          </label>

          <Input
            {...form.register("sku")}
            placeholder="APPLE-001"
          />

          {form.formState.errors.sku && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.sku.message}
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Product Name
          </label>

          <Input
            {...form.register("name")}
            placeholder="Apple iPhone 16"
          />

          {form.formState.errors.name && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.name.message}
            </p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="mb-2 block text-sm font-medium">
            Category
          </label>

          <Input
            {...form.register("category")}
            placeholder="Electronics"
          />

          {form.formState.errors.category && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.category.message}
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Unit Price
          </label>

          <Input
            type="number"
            step="0.01"
            {...form.register("unit_price", {
              valueAsNumber: true,
            })}
          />

          {form.formState.errors.unit_price && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.unit_price.message}
            </p>
          )}
        </div>
      </div>

      <div>
        <label className="mb-2 block text-sm font-medium">
          Reorder Level
        </label>

        <Input
          type="number"
          {...form.register("reorder_level", {
            valueAsNumber: true,
          })}
        />

        {form.formState.errors.reorder_level && (
          <p className="mt-1 text-sm text-red-500">
            {form.formState.errors.reorder_level.message}
          </p>
        )}
      </div>

      <div>
        <label className="mb-2 block text-sm font-medium">
          Description
        </label>

        <Textarea
          rows={4}
          {...form.register("description")}
          placeholder="Product description..."
        />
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
          {isSubmitting ? "Saving..." : submitLabel}
        </Button>
      </div>
    </form>
  );
}