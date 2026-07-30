"use client";

import { Product } from "@/types/product";

import EditProductDialog from "./EditProductDialog";

import DeleteProductDialog from "./DeleteProductDialog";

import ToggleStatusButton from "./ToggleStatusButton";

import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

interface Props {
  products: Product[];
}

export default function ProductTable({ products }: Props) {
  return (
    <div className="rounded-lg border bg-white">
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>SKU</TableHead>

            <TableHead>Name</TableHead>

            <TableHead>Category</TableHead>

            <TableHead>Price</TableHead>

            <TableHead>Reorder Level</TableHead>

            <TableHead>Status</TableHead>

            <TableHead>Actions</TableHead>
          </TableRow>
        </TableHeader>

        <TableBody>
          {products.map((product) => (
            <TableRow key={product.id}>
              <TableCell className="font-medium">{product.sku}</TableCell>

              <TableCell>{product.name}</TableCell>

              <TableCell>{product.category}</TableCell>

              <TableCell>₹{product.unit_price.toLocaleString()}</TableCell>

              <TableCell>{product.reorder_level}</TableCell>

              <TableCell>
                {product.is_active ? (
                  <span className="rounded-full bg-green-100 px-3 py-1 text-xs text-green-700">
                    Active
                  </span>
                ) : (
                  <span className="rounded-full bg-red-100 px-3 py-1 text-xs text-red-700">
                    Inactive
                  </span>
                )}
              </TableCell>

              <TableCell>
                <div className="flex gap-2">
                  <EditProductDialog product={product} />

                  <ToggleStatusButton product={product} />

                  <DeleteProductDialog product={product} />
                </div>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
