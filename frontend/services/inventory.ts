import { api } from "@/lib/api";

import { Inventory, PaginatedInventory } from "@/types/inventory";

import { InventoryOption } from "@/types/common";

import {
  CreateInventoryForm,
  UpdateInventoryForm,
} from "@/schemas/inventory";

interface GetInventoryParams {
  page?: number;
  search?: string;
  product_id?: number;
  warehouse_id?: number;
  sort?: string;
}

export function getInventory(
  params: GetInventoryParams
) {
  const searchParams = new URLSearchParams();

  if (params.page)
    searchParams.set(
      "page",
      params.page.toString()
    );

  if (params.search)
    searchParams.set(
      "search",
      params.search
    );

  if (params.product_id)
    searchParams.set(
      "product_id",
      params.product_id.toString()
    );

  if (params.warehouse_id)
    searchParams.set(
      "warehouse_id",
      params.warehouse_id.toString()
    );

  if (params.sort)
    searchParams.set(
      "sort",
      params.sort
    );

  return api<
    PaginatedInventory
  >(`/inventory?${searchParams}`);
}

export function createInventory(
  inventory: CreateInventoryForm
) {
  return api<Inventory>("/inventory", {
    method: "POST",
    body: JSON.stringify(inventory),
  });
}

export function updateInventory(
  id: number,
  inventory: UpdateInventoryForm
) {
  return api<Inventory>(
    `/inventory/${id}`,
    {
      method: "PUT",
      body: JSON.stringify(inventory),
    }
  );
}

export function deleteInventory(
  id: number
) {
  return api<void>(
    `/inventory/${id}`,
    {
      method: "DELETE",
    }
  );
}

export function getInventoryOptions() {
  return api<InventoryOption[]>("/inventory/options");
}