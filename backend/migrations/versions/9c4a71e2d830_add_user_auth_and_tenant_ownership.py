"""add user auth and tenant ownership

Revision ID: 9c4a71e2d830
Revises: b3928f0d7c12
Create Date: 2026-11-20

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9c4a71e2d830"
down_revision: Union[str, Sequence[str], None] = "b3928f0d7c12"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TENANT_TABLES = (
    "products",
    "warehouses",
    "inventory",
    "inventory_transactions",
    "copilot_conversations",
    "copilot_messages",
    "copilot_turns",
)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "email_verification_tokens",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "token_hash",
            name="uq_email_verification_tokens_token_hash",
        ),
    )
    op.create_index(
        "ix_email_verification_tokens_user_id",
        "email_verification_tokens",
        ["user_id"],
    )
    op.create_table(
        "auth_rate_limit_buckets",
        sa.Column("key", sa.String(length=64), nullable=False),
        sa.Column(
            "window_started_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("key"),
    )

    for table in TENANT_TABLES:
        op.add_column(
            table,
            sa.Column("owner_id", sa.Integer(), nullable=True),
        )
        op.create_foreign_key(
            f"fk_{table}_owner_id_users",
            table,
            "users",
            ["owner_id"],
            ["id"],
            ondelete="RESTRICT",
        )
        op.create_index(
            f"ix_{table}_owner_id",
            table,
            ["owner_id"],
        )

    op.drop_index("ix_products_sku", table_name="products")
    op.create_unique_constraint(
        "uq_products_owner_sku",
        "products",
        ["owner_id", "sku"],
    )
    op.create_index("ix_products_sku", "products", ["sku"], unique=False)
    op.drop_index("ix_warehouses_code", table_name="warehouses")
    op.create_unique_constraint(
        "uq_warehouses_owner_code",
        "warehouses",
        ["owner_id", "code"],
    )
    op.create_index(
        "ix_warehouses_code",
        "warehouses",
        ["code"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_warehouses_owner_code",
        "warehouses",
        type_="unique",
    )
    op.drop_index("ix_warehouses_code", table_name="warehouses")
    op.create_index(
        "ix_warehouses_code",
        "warehouses",
        ["code"],
        unique=True,
    )
    op.drop_constraint(
        "uq_products_owner_sku",
        "products",
        type_="unique",
    )
    op.drop_index("ix_products_sku", table_name="products")
    op.create_index(
        "ix_products_sku",
        "products",
        ["sku"],
        unique=True,
    )

    for table in reversed(TENANT_TABLES):
        op.drop_index(f"ix_{table}_owner_id", table_name=table)
        op.drop_constraint(
            f"fk_{table}_owner_id_users",
            table,
            type_="foreignkey",
        )
        op.drop_column(table, "owner_id")

    op.drop_index(
        "ix_email_verification_tokens_user_id",
        table_name="email_verification_tokens",
    )
    op.drop_table("email_verification_tokens")
    op.drop_table("auth_rate_limit_buckets")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
