"use client";

import { Skeleton } from "@/components/ui/skeleton";

export default function DashboardSkeleton() {
  return (
    <div className="space-y-8">
      {/* Page Title */}
      <div className="space-y-2">
        <Skeleton className="h-9 w-56" />
        <Skeleton className="h-4 w-96" />
      </div>

      {/* Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 8 }).map((_, index) => (
          <div
            key={index}
            className="rounded-xl border bg-white p-6"
          >
            <Skeleton className="mb-4 h-4 w-24" />

            <Skeleton className="mb-2 h-9 w-20" />

            <Skeleton className="h-3 w-32" />
          </div>
        ))}
      </div>

      {/* Health + Trend */}
      <div className="grid gap-6 xl:grid-cols-3">
        <div className="rounded-xl border bg-white p-6">
          <Skeleton className="mb-6 h-6 w-40" />

          <div className="space-y-4">
            {Array.from({ length: 3 }).map((_, index) => (
              <Skeleton
                key={index}
                className="h-12 w-full"
              />
            ))}
          </div>
        </div>

        <div className="rounded-xl border bg-white p-6 xl:col-span-2">
          <Skeleton className="mb-6 h-6 w-56" />

          <Skeleton className="h-80 w-full rounded-lg" />
        </div>
      </div>

      {/* Category + Warehouse */}
      <div className="grid gap-6 xl:grid-cols-2">
        <div className="rounded-xl border bg-white p-6">
          <Skeleton className="mb-6 h-6 w-52" />

          <Skeleton className="mx-auto h-80 w-80 rounded-full" />
        </div>

        <div className="rounded-xl border bg-white p-6">
          <Skeleton className="mb-6 h-6 w-52" />

          <div className="space-y-3">
            {Array.from({ length: 5 }).map((_, index) => (
              <Skeleton
                key={index}
                className="h-12 w-full"
              />
            ))}
          </div>
        </div>
      </div>

      {/* Recent Transactions */}
      <div className="rounded-xl border bg-white p-6">
        <Skeleton className="mb-6 h-6 w-56" />

        <div className="space-y-3">
          {Array.from({ length: 5 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-12 w-full"
            />
          ))}
        </div>
      </div>

      {/* Low Stock */}
      <div className="rounded-xl border bg-white p-6">
        <Skeleton className="mb-6 h-6 w-48" />

        <div className="space-y-3">
          {Array.from({ length: 5 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-12 w-full"
            />
          ))}
        </div>
      </div>

      {/* Top Products */}
      <div className="rounded-xl border bg-white p-6">
        <Skeleton className="mb-6 h-6 w-48" />

        <div className="space-y-3">
          {Array.from({ length: 5 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-12 w-full"
            />
          ))}
        </div>
      </div>

      {/* Alerts */}
      <div className="rounded-xl border bg-white p-6">
        <Skeleton className="mb-6 h-6 w-32" />

        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, index) => (
            <Skeleton
              key={index}
              className="h-20 w-full"
            />
          ))}
        </div>
      </div>
    </div>
  );
}