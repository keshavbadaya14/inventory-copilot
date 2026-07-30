"use client";

import { useEffect, useState } from "react";

import { useDebounce } from "@/hooks/use-debounce";
import { useProducts } from "@/hooks/use-products";
import EmptyState from "@/components/common/EmptyState";
import ErrorState from "@/components/common/ErrorState";
import ProductToolbar from "@/components/products/ProductToolbar";
import ProductTable from "@/components/products/ProductTable";
import ProductTableSkeleton from "@/components/products/ProductTableSkeleton";
import Pagination from "@/components/common/Pagination";

export default function ProductsPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [status, setStatus] = useState("all");
  const [sort, setSort] = useState("-created_at");

  const debouncedSearch = useDebounce(search);

  const { data, isLoading, isError, error, refetch } = useProducts({
    page,
    search: debouncedSearch,
    category: category === "all" ? undefined : category,
    isActive: status === "all" ? undefined : status === "active",
    sort,
  });

  useEffect(() => {
    setPage(1);
  }, [debouncedSearch, category, status, sort]);

  useEffect(() => {
    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }, [page]);

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Products</h1>

      <ProductToolbar
        search={search}
        onSearchChange={setSearch}
        category={category}
        onCategoryChange={setCategory}
        status={status}
        onStatusChange={setStatus}
        sort={sort}
        onSortChange={setSort}
      />

      {isLoading ? (
        <ProductTableSkeleton />
      ) : isError ? (
        <ErrorState
          message={error instanceof Error ? error.message : undefined}
          onRetry={refetch}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No products found"
          description="Try changing your search or filters."
        />
      ) : (
        <>
          <ProductTable products={data.items} />

          <Pagination
            page={page}
            totalPages={data.pagination.total_pages}
            onPageChange={setPage}
          />
        </>
      )}
    </div>
  );
}
