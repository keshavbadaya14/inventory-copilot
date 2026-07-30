from sqlalchemy import func

def apply_filters(
    statement,
    **filters,
):
    """
    Apply equality-based filters.

    Example:
        apply_filters(
            statement,
            category=("Electronics", Product.category),
            is_active=(True, Product.is_active),
        )
    """

    for _, (value, column) in filters.items():

        if value is None:
            continue

        if isinstance(value, str):
            statement = statement.where(
                func.lower(column) == value.lower()
            )
        else:
            statement = statement.where(column == value)

    return statement