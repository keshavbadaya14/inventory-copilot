"use client";

import { useEffect, useState } from "react";

import { useDebounce } from "@/hooks/use-debounce";
import { useTransactions } from "@/hooks/use-transactions";
import { TransactionType } from "@/types/transaction";

import EmptyState from "@/components/common/EmptyState";
import ErrorState from "@/components/common/ErrorState";
import Pagination from "@/components/common/Pagination";

import TransactionToolbar from "@/components/transactions/TransactionsToolbar";
import TransactionTable from "@/components/transactions/TransactionTable";
import TransactionTableSkeleton from "@/components/transactions/TransactionTableSkeleton";

export default function TransactionsPage() {
  const [page, setPage] = useState(1);

  const [search, setSearch] = useState("");

  const [warehouse, setWarehouse] =
    useState("all");

  const [transactionType, setTransactionType] =
  useState<TransactionType | "all">("all");

  const [sort, setSort] =
    useState("-created_at");

  const debouncedSearch =
    useDebounce(search);

  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
  } = useTransactions({
    page,
    search: debouncedSearch,

    warehouse_id:
      warehouse === "all"
        ? undefined
        : Number(warehouse),

    transaction_type:
      transactionType === "all"
        ? undefined
        : transactionType,

    sort,
  });

  useEffect(() => {
    setPage(1);
  }, [
    debouncedSearch,
    warehouse,
    transactionType,
    sort,
  ]);

  useEffect(() => {
    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }, [page]);

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">
        Inventory Transactions
      </h1>

      <TransactionToolbar
        search={search}
        onSearchChange={setSearch}
        warehouse={warehouse}
        onWarehouseChange={
          setWarehouse
        }
        transactionType={
          transactionType
        }
        onTransactionTypeChange={
          setTransactionType
        }
        sort={sort}
        onSortChange={setSort}
      />

      {isLoading ? (
        <TransactionTableSkeleton />
      ) : isError ? (
        <ErrorState
          message={
            error instanceof Error
              ? error.message
              : undefined
          }
          onRetry={refetch}
        />
      ) : !data ||
        data.items.length === 0 ? (
        <EmptyState
          title="No transactions found"
          description="Try changing your search or filters."
        />
      ) : (
        <>
          <TransactionTable
            transactions={data.items}
          />

          <Pagination
            page={page}
            totalPages={
              data.pagination.total_pages
            }
            onPageChange={setPage}
          />
        </>
      )}
    </div>
  );
}