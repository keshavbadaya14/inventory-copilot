import { z } from "zod";

export const createTransactionSchema = z.object({
  inventory_id: z
    .number({
      error: "Please select inventory.",
    })
    .int()
    .positive(),

  transaction_type: z.enum([
    "INITIAL_STOCK",
    "PURCHASE",
    "SALE",
    "RETURN",
    "DAMAGE",
    "ADJUSTMENT",
    "TRANSFER_IN",
    "TRANSFER_OUT",
  ]),

  quantity: z
    .number({
      error: "Quantity is required.",
    })
    .int()
    .positive("Quantity must be greater than 0."),

  remarks: z.string().optional(),
});

export type CreateTransactionForm = z.infer<
  typeof createTransactionSchema
>;