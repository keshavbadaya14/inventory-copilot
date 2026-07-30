"use client";

import { Search } from "lucide-react";

import { Input } from "@/components/ui/input";

import CreateInventoryDialog from "./CreateInventoryDialog";

import { useProductOptions } from "@/hooks/use-product-options";
import { useWarehouseOptions } from "@/hooks/use-warehouse-options";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

interface Props {
  search: string;
  onSearchChange: (value: string) => void;

  product: string;
  onProductChange: (value: string) => void;

  warehouse: string;
  onWarehouseChange: (value: string) => void;

  sort: string;
  onSortChange: (value: string) => void;
}

export default function InventoryToolbar({
  search,
  onSearchChange,
  product,
  onProductChange,
  warehouse,
  onWarehouseChange,
  sort,
  onSortChange,
}: Props) {
  const { data: products = [] } = useProductOptions();

  const { data: warehouses = [] } = useWarehouseOptions();

  return (
    <div className="flex items-center justify-between gap-4">
      <div className="flex items-center gap-4">
        <div className="relative w-80">
          <Search
            className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
            size={18}
          />

          <Input
            placeholder="Search inventory..."
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            className="pl-10"
          />
        </div>

        <Select value={product} onValueChange={onProductChange}>
          <SelectTrigger className="w-52">
            <SelectValue placeholder="All Products" />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">All Products</SelectItem>

            {products.map((product) => (
              <SelectItem key={product.id} value={String(product.id)}>
                {product.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={warehouse} onValueChange={onWarehouseChange}>
          <SelectTrigger className="w-56">
            <SelectValue placeholder="All Warehouses" />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">All Warehouses</SelectItem>

            {warehouses.map((warehouse) => (
              <SelectItem key={warehouse.id} value={String(warehouse.id)}>
                {warehouse.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select value={sort} onValueChange={onSortChange}>
          <SelectTrigger className="w-56">
            <SelectValue />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="product_name">Product (A-Z)</SelectItem>

            <SelectItem value="-product_name">Product (Z-A)</SelectItem>

            <SelectItem value="warehouse_name">Warehouse (A-Z)</SelectItem>

            <SelectItem value="-warehouse_name">Warehouse (Z-A)</SelectItem>

            <SelectItem value="-available_quantity">Highest Stock</SelectItem>

            <SelectItem value="available_quantity">Lowest Stock</SelectItem>

            <SelectItem value="sku">SKU (A-Z)</SelectItem>

            <SelectItem value="-sku">SKU (Z-A)</SelectItem>

            <SelectItem value="category">Category (A-Z)</SelectItem>

            <SelectItem value="-category">Category (Z-A)</SelectItem>

            <SelectItem value="-quantity">Highest Quantity</SelectItem>

            <SelectItem value="quantity">Lowest Quantity</SelectItem>

            <SelectItem value="-reserved_quantity">Highest Reserved</SelectItem>

            <SelectItem value="reserved_quantity">Lowest Reserved</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <CreateInventoryDialog />
    </div>
  );
}
