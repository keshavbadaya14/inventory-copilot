import { api } from "@/lib/api";

import {
  InventoryTransaction,
  PaginatedTransactions,
  TransactionType,
} from "@/types/transaction";

import { CreateTransactionForm } from "@/schemas/transaction";

interface GetTransactionsParams {
  page?: number;
  search?: string;
  transaction_type?: TransactionType;
  warehouse_id?: number;
  sort?: string;
}

export function getTransactions(
  params: GetTransactionsParams
) {
  const searchParams = new URLSearchParams();

  if (params.page) {
    searchParams.set(
      "page",
      params.page.toString()
    );
  }

  if (params.search) {
    searchParams.set("search", params.search);
  }

  if (params.transaction_type) {
    searchParams.set(
      "transaction_type",
      params.transaction_type
    );
  }

  if (params.warehouse_id) {
    searchParams.set(
      "warehouse_id",
      params.warehouse_id.toString()
    );
  }

  if (params.sort) {
    searchParams.set("sort", params.sort);
  }

  return api<PaginatedTransactions>(
    `/inventory-transactions?${searchParams.toString()}`
  );
}

export function createTransaction(
  transaction: CreateTransactionForm
) {
  return api<InventoryTransaction>(
    "/inventory-transactions",
    {
      method: "POST",
      body: JSON.stringify(transaction),
    }
  );
}

export function getInventoryHistory(
  inventoryId: number
) {
  return api<InventoryTransaction[]>(
    `/inventory-transactions/inventory/${inventoryId}`
  );
}