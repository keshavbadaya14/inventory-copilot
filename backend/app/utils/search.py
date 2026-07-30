from sqlalchemy import or_


def apply_search(
    statement,
    search: str | None,
    *columns,
):
    """
    Apply case-insensitive search across multiple columns.

    Example:
        apply_search(
            statement,
            "apple",
            Product.name,
            Product.sku,
            Product.description,
        )
    """

    if not search:
        return statement

    return statement.where(

        or_(

            *[
                column.ilike(f"%{search}%")
                for column in columns
            ]

        )
    )

    # SQL Query used :-

    '''
        WHERE
        name ILIKE '%apple%'
        OR sku ILIKE '%apple%'
        OR description ILIKE '%apple%'
    '''