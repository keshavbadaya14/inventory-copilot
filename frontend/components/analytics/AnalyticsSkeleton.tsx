import { Skeleton } from "@/components/ui/skeleton";

export default function AnalyticsSkeleton() {
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="space-y-2">
        <Skeleton className="h-9 w-56" />
        <Skeleton className="h-5 w-96" />
      </div>

      {/* KPI Cards */}
      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
        {Array.from({ length: 6 }).map((_, index) => (
          <div
            key={index}
            className="rounded-xl border bg-white p-6 shadow-sm"
          >
            <Skeleton className="mb-4 h-5 w-32" />
            <Skeleton className="mb-2 h-10 w-36" />
            <Skeleton className="h-4 w-24" />
          </div>
        ))}
      </div>

      {/* Purchase vs Sales Chart */}
      <div className="rounded-xl border bg-white p-6 shadow-sm">
        <Skeleton className="mb-2 h-6 w-60" />
        <Skeleton className="mb-6 h-4 w-80" />
        <Skeleton className="h-[360px] w-full rounded-lg" />
      </div>

      {/* Warehouse + Category */}
      <div className="grid gap-6 lg:grid-cols-2">
        {Array.from({ length: 2 }).map((_, index) => (
          <div
            key={index}
            className="rounded-xl border bg-white p-6 shadow-sm"
          >
            <Skeleton className="mb-2 h-6 w-52" />
            <Skeleton className="mb-6 h-4 w-64" />
            <Skeleton className="h-[360px] w-full rounded-lg" />
          </div>
        ))}
      </div>

      {/* Top Products */}
      <div className="rounded-xl border bg-white p-6 shadow-sm">
        <Skeleton className="mb-2 h-6 w-48" />
        <Skeleton className="mb-6 h-4 w-72" />

        <div className="space-y-3">
          {Array.from({ length: 6 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-12 w-full"
            />
          ))}
        </div>
      </div>

      {/* Low Stock Trend */}
      <div className="rounded-xl border bg-white p-6 shadow-sm">
        <Skeleton className="mb-2 h-6 w-48" />
        <Skeleton className="mb-6 h-4 w-72" />
        <Skeleton className="h-[360px] w-full rounded-lg" />
      </div>
    </div>
  );
}