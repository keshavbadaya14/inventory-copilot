"use client";

import { Warehouse } from "@/types/warehouse";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

import { Badge } from "@/components/ui/badge";

import EditWarehouseDialog from "./EditWarehouseDialog";
import DeleteWarehouseDialog from "./DeleteWarehouseDialog";
import ToggleWarehouseStatusButton from "./ToggleWarehouseStatusButton";

interface Props {
  warehouses: Warehouse[];
}

export default function WarehouseTable({
  warehouses,
}: Props) {
  return (
    <div className="rounded-lg border">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Code</TableHead>
            <TableHead>Name</TableHead>
            <TableHead>City</TableHead>
            <TableHead>State</TableHead>
            <TableHead>Country</TableHead>
            <TableHead>Status</TableHead>
            <TableHead className="w-72">
              Actions
            </TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {warehouses.map((warehouse) => (
            <TableRow key={warehouse.id}>
              <TableCell className="font-medium">
                {warehouse.code}
              </TableCell>

              <TableCell>
                {warehouse.name}
              </TableCell>

              <TableCell>
                {warehouse.city}
              </TableCell>

              <TableCell>
                {warehouse.state}
              </TableCell>

              <TableCell>
                {warehouse.country}
              </TableCell>

              <TableCell>
                <Badge
                  variant={
                    warehouse.is_active
                      ? "default"
                      : "secondary"
                  }
                >
                  {warehouse.is_active
                    ? "Active"
                    : "Inactive"}
                </Badge>
              </TableCell>

              <TableCell>
                <div className="flex gap-2">
                  <EditWarehouseDialog
                    warehouse={warehouse}
                  />

                  <DeleteWarehouseDialog
                    warehouse={warehouse}
                  />

                  <ToggleWarehouseStatusButton
                    warehouse={warehouse}
                  />
                </div>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}