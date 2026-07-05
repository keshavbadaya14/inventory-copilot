from enum import Enum


class TransactionType(str, Enum):
    """
    Different inventory movement types.
    """

    INITIAL_STOCK = "INITIAL_STOCK"

    PURCHASE = "PURCHASE"

    SALE = "SALE"

    RETURN = "RETURN"

    DAMAGE = "DAMAGE"

    ADJUSTMENT = "ADJUSTMENT"

    TRANSFER_IN = "TRANSFER_IN"

    TRANSFER_OUT = "TRANSFER_OUT"