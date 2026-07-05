class InsufficientStockError(Exception):
    """
    Raised when there is not enough stock for a transaction.
    """

    def __init__(
        self,
        available: int,
        requested: int,
    ):
        super().__init__(
            f"Insufficient stock. Available: {available}, Requested: {requested}."
        )


class InvalidTransactionError(Exception):
    """
    Raised when an unsupported transaction type is used.
    """

    def __init__(self, transaction_type: str):
        super().__init__(
            f"Unsupported transaction type: {transaction_type}"
        )