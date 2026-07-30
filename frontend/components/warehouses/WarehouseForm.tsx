"use client";

import { UseFormReturn } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";

import { CreateWarehouseForm } from "@/schemas/warehouse";

interface WarehouseFormProps {
  form: UseFormReturn<CreateWarehouseForm>;
  onSubmit: (data: CreateWarehouseForm) => void;
  submitLabel: string;
  isSubmitting: boolean;
  onCancel: () => void;
}

export default function WarehouseForm({
  form,
  onSubmit,
  submitLabel,
  isSubmitting,
  onCancel,
}: WarehouseFormProps) {
  return (
    <form
      className="space-y-5"
      onSubmit={form.handleSubmit(onSubmit)}
    >
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="mb-2 block text-sm font-medium">
            Warehouse Code
          </label>

          <Input
            {...form.register("code")}
            placeholder="WH-JPR-001"
          />

          {form.formState.errors.code && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.code.message}
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Warehouse Name
          </label>

          <Input
            {...form.register("name")}
            placeholder="Jaipur Central Warehouse"
          />

          {form.formState.errors.name && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.name.message}
            </p>
          )}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div>
          <label className="mb-2 block text-sm font-medium">
            City
          </label>

          <Input
            {...form.register("city")}
            placeholder="Jaipur"
          />

          {form.formState.errors.city && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.city.message}
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            State
          </label>

          <Input
            {...form.register("state")}
            placeholder="Rajasthan"
          />

          {form.formState.errors.state && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.state.message}
            </p>
          )}
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Country
          </label>

          <Input
            {...form.register("country")}
            placeholder="India"
          />

          {form.formState.errors.country && (
            <p className="mt-1 text-sm text-red-500">
              {form.formState.errors.country.message}
            </p>
          )}
        </div>
      </div>

      <div>
        <label className="mb-2 block text-sm font-medium">
          Address
        </label>

        <Textarea
          rows={4}
          {...form.register("address")}
          placeholder="Full warehouse address..."
        />

        {form.formState.errors.address && (
          <p className="mt-1 text-sm text-red-500">
            {form.formState.errors.address.message}
          </p>
        )}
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