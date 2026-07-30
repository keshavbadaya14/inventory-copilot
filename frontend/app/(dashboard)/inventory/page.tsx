"use client";

import { useEffect, useState } from "react";

import { useDebounce } from "@/hooks/use-debounce";
import { useInventory } from "@/hooks/use-inventory";

import EmptyState from "@/components/common/EmptyState";
import ErrorState from "@/components/common/ErrorState";
import Pagination from "@/components/common/Pagination";

import InventoryToolbar from "@/components/inventory/InventoryToolbar";
import InventoryTable from "@/components/inventory/InventoryTable";
import InventoryTableSkeleton from "@/components/inventory/InventoryTableSkeleton";

export default function InventoryPage() {
  const [page, setPage] = useState(1);

  const [search, setSearch] = useState("");

  const [product, setProduct] = useState("all");

  const [warehouse, setWarehouse] = useState("all");

  const [sort, setSort] =
    useState("-available_quantity");

  const debouncedSearch =
    useDebounce(search);

  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
  } = useInventory({
    page,
    search: debouncedSearch,
    product_id:
      product === "all"
        ? undefined
        : Number(product),
    warehouse_id:
      warehouse === "all"
        ? undefined
        : Number(warehouse),
    sort,
  });

  useEffect(() => {
    setPage(1);
  }, [
    debouncedSearch,
    product,
    warehouse,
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
        Inventory
      </h1>

      <InventoryToolbar
        search={search}
        onSearchChange={setSearch}
        product={product}
        onProductChange={setProduct}
        warehouse={warehouse}
        onWarehouseChange={
          setWarehouse
        }
        sort={sort}
        onSortChange={setSort}
      />

      {isLoading ? (
        <InventoryTableSkeleton />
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
          title="No inventory found"
          description="Try changing your search or filters."
        />
      ) : (
        <>
          <InventoryTable
            inventories={data.items}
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