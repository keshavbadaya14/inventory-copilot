"use client";

import { Input } from "@/components/ui/input";

import CreateTransactionDialog from "./CreateTransactionDialog";

import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

import { useWarehouseOptions } from "@/hooks/use-warehouse-options";

import { TransactionType } from "@/types/transaction";
import { TRANSACTION_TYPES } from "@/lib/transaction";

interface Props {
  search: string;
  onSearchChange: (value: string) => void;

  warehouse: string;
  onWarehouseChange: (value: string) => void;

  transactionType: TransactionType | "all";
  onTransactionTypeChange: (
    value: TransactionType | "all"
  ) => void;

  sort: string;
  onSortChange: (value: string) => void;
}

export default function TransactionToolbar({
  search,
  onSearchChange,
  warehouse,
  onWarehouseChange,
  transactionType,
  onTransactionTypeChange,
  sort,
  onSortChange,
}: Props) {
  const { data: warehouses = [] } =
    useWarehouseOptions();

  return (
    <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
      <div className="flex flex-1 flex-wrap gap-3">
        <Input
          placeholder="Search product or SKU..."
          value={search}
          onChange={(e) =>
            onSearchChange(e.target.value)
          }
          className="w-full lg:w-72"
        />

        <Select
          value={warehouse}
          onValueChange={onWarehouseChange}
        >
          <SelectTrigger className="w-[220px]">
            <SelectValue placeholder="Warehouse" />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">
              All Warehouses
            </SelectItem>

            {warehouses.map((warehouse) => (
              <SelectItem
                key={warehouse.id}
                value={String(warehouse.id)}
              >
                {warehouse.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select
          value={transactionType}
          onValueChange={(value) =>
            onTransactionTypeChange(
              value as TransactionType | "all"
            )
          }
        >
          <SelectTrigger className="w-[220px]">
            <SelectValue placeholder="Transaction Type" />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">
              All Types
            </SelectItem>

            {TRANSACTION_TYPES.map((type) => (
              <SelectItem
                key={type.value}
                value={type.value}
              >
                {type.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Select
          value={sort}
          onValueChange={onSortChange}
        >
          <SelectTrigger className="w-[220px]">
            <SelectValue />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="-created_at">
              Newest First
            </SelectItem>

            <SelectItem value="created_at">
              Oldest First
            </SelectItem>

            <SelectItem value="product_name">
              Product (A-Z)
            </SelectItem>

            <SelectItem value="-product_name">
              Product (Z-A)
            </SelectItem>

            <SelectItem value="warehouse_name">
              Warehouse (A-Z)
            </SelectItem>

            <SelectItem value="-warehouse_name">
              Warehouse (Z-A)
            </SelectItem>

            <SelectItem value="-quantity">
              Quantity (High-Low)
            </SelectItem>

            <SelectItem value="quantity">
              Quantity (Low-High)
            </SelectItem>
          </SelectContent>
        </Select>
      </div>

      <CreateTransactionDialog />
    </div>
  );
}