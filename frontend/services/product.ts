import { api } from "@/lib/api";
import { Product, PaginatedProducts } from "@/types/product";
import { CreateProductForm } from "@/schemas/product";
import { SelectOption } from "@/types/common";

interface ProductParams {
  page?: number;
  pageSize?: number;
  search?: string;
  category?: string;
  isActive?: boolean;
  sort?: string;
}

export function getCategories() {
  return api<string[]>("/products/categories");
}
export function getProducts({
  page = 1,
  pageSize = 10,
  search = "",
  category,
  isActive,
  sort,
}: ProductParams) {
  const params = new URLSearchParams();

  params.set("page", page.toString());
  params.set("page_size", pageSize.toString());

  if (search) params.set("search", search);
  if (category) params.set("category", category);
  if (isActive !== undefined) params.set("is_active", String(isActive));
  if (sort) params.set("sort", sort);

  return api<PaginatedProducts>(`/products?${params.toString()}`);
}

export function createProduct(product: CreateProductForm) {
  return api<Product>("/products", {
    method: "POST",
    body: JSON.stringify(product),
  });
}

export function updateProduct(
  id: number,
  product: CreateProductForm
) {
  return api<Product>(`/products/${id}`, {
    method: "PUT",
    body: JSON.stringify(product),
  });
}

export function deleteProduct(id: number) {
  return api<void>(`/products/${id}`, {
    method: "DELETE",
  });
}

export function toggleProductStatus(id: number) {
  return api<Product>(`/products/${id}/status`, {
    method: "PATCH",
  });
}

export function getProductOptions() {
  return api<SelectOption[]>("/products/options");
}