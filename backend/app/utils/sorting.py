from sqlalchemy import asc, desc
from typing import Any

def apply_sorting(
    statement,
    sortable_fields: Any,
    sort: str | None,
):
    """
    Apply sorting to a SQLAlchemy statement.

    Supports:
        - SQLAlchemy model
        - Dictionary of sortable fields

    Example:
        sort=name
        sort=-unit_price
        sort=-created_at
    """

    if not sort:
        return statement

    descending = sort.startswith("-")

    field_name = sort.lstrip("+-")

    if isinstance(sortable_fields, dict):
        column = sortable_fields.get(field_name)

    else:
        column = getattr(
            sortable_fields,
            field_name,
            None,
        )

    if column is None:
        return statement

    if descending:
        return statement.order_by(desc(column))

    return statement.order_by(asc(column))