import { api } from "@/lib/api";

import { SelectOption } from "@/types/common";

import {
  Warehouse,
  PaginatedWarehouses,
} from "@/types/warehouse";

import {
  CreateWarehouseForm,
} from "@/schemas/warehouse";

interface WarehouseParams {
  page?: number;
  pageSize?: number;
  search?: string;
  city?: string;
  isActive?: boolean;
  sort?: string;
}

export function getWarehouses({
  page = 1,
  pageSize = 10,
  search = "",
  city,
  isActive,
  sort,
}: WarehouseParams) {
  const params = new URLSearchParams();

  params.set("page", page.toString());
  params.set("page_size", pageSize.toString());

  if (search) params.set("search", search);
  if (city) params.set("city", city);

  if (isActive !== undefined)
    params.set("is_active", String(isActive));

  if (sort)
    params.set("sort", sort);

  return api<PaginatedWarehouses>(
    `/warehouses?${params.toString()}`
  );
}

export function createWarehouse(
  warehouse: CreateWarehouseForm,
) {
  return api<Warehouse>("/warehouses", {
    method: "POST",
    body: JSON.stringify(warehouse),
  });
}

export function updateWarehouse(
  id: number,
  warehouse: CreateWarehouseForm,
) {
  return api<Warehouse>(
    `/warehouses/${id}`,
    {
      method: "PUT",
      body: JSON.stringify(warehouse),
    }
  );
}

export function deleteWarehouse(id: number) {
  return api<void>(
    `/warehouses/${id}`,
    {
      method: "DELETE",
    }
  );
}

export function updateWarehouseStatus(
  id: number,
  is_active: boolean,
) {
  return api<Warehouse>(
    `/warehouses/${id}/status`,
    {
      method: "PATCH",
      body: JSON.stringify({
        is_active,
      }),
    }
  );
}

export function getWarehouseOptions() {
  return api<SelectOption[]>("/warehouses/options");
}