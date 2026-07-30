"use client";

import { useEffect, useState } from "react";

import { Product } from "@/types/product";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";

import { Button } from "@/components/ui/button";

import ProductForm from "./ProductForm";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  createProductSchema,
  CreateProductForm,
} from "@/schemas/product";

import { useUpdateProduct } from "@/hooks/use-update-product";

import { toast } from "sonner";

interface Props {
  product: Product;
}

export default function EditProductDialog({
  product,
}: Props) {
  const [open, setOpen] = useState(false);

  const updateProductMutation = useUpdateProduct();

  const form = useForm<CreateProductForm>({
    resolver: zodResolver(createProductSchema),

    defaultValues: {
      sku: "",
      name: "",
      description: "",
      category: "",
      unit_price: 0,
      reorder_level: 0,
      is_active: true,
    },
  });

  useEffect(() => {
    if (!open) return;

    form.reset({
      sku: product.sku,
      name: product.name,
      description: product.description ?? "",
      category: product.category,
      unit_price: product.unit_price,
      reorder_level: product.reorder_level,
      is_active: product.is_active,
    });
  }, [open, product, form]);

  async function onSubmit(data: CreateProductForm) {
    try {
      await updateProductMutation.mutateAsync({
        id: product.id,
        product: data,
      });

      toast.success("Product updated successfully.");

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
            Edit Product
          </DialogTitle>
        </DialogHeader>

        <ProductForm
          form={form}
          onSubmit={onSubmit}
          submitLabel="Save Changes"
          isSubmitting={updateProductMutation.isPending}
          onCancel={() => setOpen(false)}
        />
      </DialogContent>
    </Dialog>
  );
}