import { TransactionType } from "@/types/transaction";

export const TRANSACTION_TYPES: {
  value: TransactionType;
  label: string;
}[] = [
  {
    value: "INITIAL_STOCK",
    label: "Initial Stock",
  },
  {
    value: "PURCHASE",
    label: "Purchase",
  },
  {
    value: "SALE",
    label: "Sale",
  },
  {
    value: "RETURN",
    label: "Return",
  },
  {
    value: "DAMAGE",
    label: "Damage",
  },
  {
    value: "ADJUSTMENT",
    label: "Adjustment",
  },
  {
    value: "TRANSFER_IN",
    label: "Transfer In",
  },
  {
    value: "TRANSFER_OUT",
    label: "Transfer Out",
  },
];

export function getTransactionBadge(
  type: TransactionType
) {
  switch (type) {
    case "INITIAL_STOCK":
    case "PURCHASE":
    case "RETURN":
    case "TRANSFER_IN":
      return "bg-green-100 text-green-700";

    case "SALE":
    case "TRANSFER_OUT":
      return "bg-red-100 text-red-700";

    case "DAMAGE":
      return "bg-orange-100 text-orange-700";

    case "ADJUSTMENT":
      return "bg-blue-100 text-blue-700";

    default:
      return "bg-gray-100 text-gray-700";
  }
}

export function isOutgoing(
  type: TransactionType
) {
  return [
    "SALE",
    "TRANSFER_OUT",
    "DAMAGE",
  ].includes(type);
}

export function formatTransactionType(
  type: TransactionType
) {
  return (
    TRANSACTION_TYPES.find(
      (t) => t.value === type
    )?.label ?? type
  );
}