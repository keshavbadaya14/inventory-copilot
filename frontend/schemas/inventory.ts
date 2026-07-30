import { z } from "zod";

export const createInventorySchema = z.object({
  product_id: z
    .number({
      error: "Please select a product.",
    })
    .int(),

  warehouse_id: z
    .number({
      error: "Please select a warehouse.",
    })
    .int(),

  quantity: z
    .number({
      error: "Quantity is required.",
    })
    .int()
    .min(0, "Quantity cannot be negative."),

  reserved_quantity: z
    .number({
      error: "Reserved quantity is required.",
    })
    .int()
    .min(0, "Reserved quantity cannot be negative."),
});

export type CreateInventoryForm =
  z.infer<typeof createInventorySchema>;

export const updateInventorySchema =
  createInventorySchema.pick({
    quantity: true,
    reserved_quantity: true,
  });

export type UpdateInventoryForm =
  z.infer<typeof updateInventorySchema>;