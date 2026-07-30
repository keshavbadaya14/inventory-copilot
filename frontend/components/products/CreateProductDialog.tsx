"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";

import { useCreateProduct } from "@/hooks/use-create-product";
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

import { createProductSchema, CreateProductForm } from "@/schemas/product";

import ProductForm from "@/components/products/ProductForm";

export default function CreateProductDialog() {
  const [open, setOpen] = useState(false);

  const form = useForm<CreateProductForm>({
    resolver: zodResolver(createProductSchema),

    defaultValues: {
      sku: "",
      name: "",
      description: "",
      category: "",
      unit_price: 0,
      reorder_level: 10,
      is_active: true,
    },
  });

  const createProductMutation = useCreateProduct();

  const onSubmit = async (data: CreateProductForm) => {
    try {
      await createProductMutation.mutateAsync(data);

      toast.success(`${data.name} created successfully.`);

      form.reset();

      setOpen(false);
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Something went wrong.",
      );
    }
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>+ Add Product</Button>
      </DialogTrigger>

      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>Create Product</DialogTitle>
        </DialogHeader>

        <ProductForm
          form={form}
          onSubmit={onSubmit}
          submitLabel="Create Product"
          isSubmitting={createProductMutation.isPending}
          onCancel={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}
