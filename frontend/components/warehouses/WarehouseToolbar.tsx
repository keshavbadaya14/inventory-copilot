"use client";

import { Search } from "lucide-react";

import { Input } from "@/components/ui/input";

import CreateWarehouseDialog from "./CreateWarehouseDialog";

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

  city: string;
  onCityChange: (value: string) => void;

  status: string;
  onStatusChange: (value: string) => void;

  sort: string;
  onSortChange: (value: string) => void;
}

export default function WarehouseToolbar({
  search,
  onSearchChange,
  status,
  onStatusChange,
  sort,
  onSortChange,
}: Props) {
  return (
    <div className="flex items-center justify-between gap-4">
      <div className="flex items-center gap-4">
        <div className="relative w-80">
          <Search
            className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
            size={18}
          />

          <Input
            placeholder="Search by warehouse or city..."
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            className="pl-10"
          />
        </div>

        <Select
          value={status}
          onValueChange={onStatusChange}
        >
          <SelectTrigger className="w-44">
            <SelectValue placeholder="Status" />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="all">All Status</SelectItem>
            <SelectItem value="active">Active</SelectItem>
            <SelectItem value="inactive">Inactive</SelectItem>
          </SelectContent>
        </Select>

        <Select
          value={sort}
          onValueChange={onSortChange}
        >
          <SelectTrigger className="w-56">
            <SelectValue />
          </SelectTrigger>

          <SelectContent>
            <SelectItem value="-created_at">
              Newest First
            </SelectItem>

            <SelectItem value="created_at">
              Oldest First
            </SelectItem>

            <SelectItem value="name">
              Name (A-Z)
            </SelectItem>

            <SelectItem value="-name">
              Name (Z-A)
            </SelectItem>

            <SelectItem value="city">
              City (A-Z)
            </SelectItem>

            <SelectItem value="-city">
              City (Z-A)
            </SelectItem>
          </SelectContent>
        </Select>
      </div>

      <CreateWarehouseDialog />
    </div>
  );
}