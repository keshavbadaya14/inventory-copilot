"use client";

import { useEffect, useState } from "react";

import { useDebounce } from "@/hooks/use-debounce";
import { useWarehouses } from "@/hooks/use-warehouse";

import EmptyState from "@/components/common/EmptyState";
import ErrorState from "@/components/common/ErrorState";
import Pagination from "@/components/common/Pagination";

import WarehouseToolbar from "@/components/warehouses/WarehouseToolbar";
import WarehouseTable from "@/components/warehouses/WarehouseTable";
import WarehouseTableSkeleton from "@/components/warehouses/WarehouseTableSkeleton";

export default function WarehousesPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [city, setCity] = useState("all");
  const [status, setStatus] = useState("all");
  const [sort, setSort] = useState("-created_at");

  const debouncedSearch = useDebounce(search);

  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
  } = useWarehouses({
    page,
    search: debouncedSearch,
    city: city === "all" ? undefined : city,
    isActive:
      status === "all"
        ? undefined
        : status === "active",
    sort,
  });

  useEffect(() => {
    setPage(1);
  }, [
    debouncedSearch,
    city,
    status,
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
        Warehouses
      </h1>

      <WarehouseToolbar
        search={search}
        onSearchChange={setSearch}
        city={city}
        onCityChange={setCity}
        status={status}
        onStatusChange={setStatus}
        sort={sort}
        onSortChange={setSort}
      />

      {isLoading ? (
        <WarehouseTableSkeleton />
      ) : isError ? (
        <ErrorState
          message={
            error instanceof Error
              ? error.message
              : undefined
          }
          onRetry={refetch}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No warehouses found"
          description="Try changing your search or filters."
        />
      ) : (
        <>
          <WarehouseTable
            warehouses={data.items}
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