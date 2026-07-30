import { z } from "zod";

export const createWarehouseSchema = z.object({
  code: z
    .string()
    .min(2, "Warehouse code is required."),

  name: z
    .string()
    .min(2, "Warehouse name is required."),

  city: z
    .string()
    .min(2, "City is required."),

  state: z
    .string()
    .min(2, "State is required."),

  country: z
    .string()
    .min(2, "Country is required."),

  address: z
    .string()
    .min(5, "Address is required."),

  is_active: z.boolean(),
});

export type CreateWarehouseForm = z.infer<
  typeof createWarehouseSchema
>;