import { z } from "zod";

export const createProductSchema = z.object({
  sku: z
    .string()
    .min(1, "SKU is required"),

  name: z
    .string()
    .min(2, "Product name is required"),

  description: z.string().optional(),

  category: z
    .string()
    .min(1, "Category is required"),

  unit_price: z
    .number({
      error: "Price is required",
    })
    .positive("Price must be greater than 0"),

  reorder_level: z
    .number({
      error: "Reorder level is required",
    })
    .int()
    .min(0),

  is_active: z.boolean(),
});

export type CreateProductForm =
  z.infer<typeof createProductSchema>;