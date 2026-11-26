"""add versioned copilot turns and active branch pointer

Revision ID: b3928f0d7c12
Revises: f27c1011a431
Create Date: 2026-11-20

"""
from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision: str = "b3928f0d7c12"
down_revision: Union[str, Sequence[str], None] = "f27c1011a431"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "copilot_turns",
        sa.Column("conversation_id", sa.Integer(), nullable=False),
        sa.Column("parent_turn_id", sa.Integer(), nullable=True),
        sa.Column("user_message_id", sa.Integer(), nullable=False),
        sa.Column("assistant_message_id", sa.Integer(), nullable=False),
        sa.Column("version_group", sa.String(length=36), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["assistant_message_id"],
            ["copilot_messages.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["copilot_conversations.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["parent_turn_id"],
            ["copilot_turns.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_message_id"],
            ["copilot_messages.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "version_group",
            "version_number",
            name="uq_copilot_turn_version",
        ),
    )
    op.create_index(
        "ix_copilot_turns_conversation_id",
        "copilot_turns",
        ["conversation_id"],
    )
    op.create_index(
        "ix_copilot_turns_parent_turn_id",
        "copilot_turns",
        ["parent_turn_id"],
    )
    op.add_column(
        "copilot_conversations",
        sa.Column("active_leaf_turn_id", sa.Integer(), nullable=True),
    )

    bind = op.get_bind()
    conversations = bind.execute(
        sa.text("SELECT id FROM copilot_conversations ORDER BY id")
    ).all()
    for (conversation_id,) in conversations:
        rows = bind.execute(
            sa.text(
                "SELECT id, role FROM copilot_messages "
                "WHERE conversation_id = :conversation_id ORDER BY id"
            ),
            {"conversation_id": conversation_id},
        ).all()
        parent_turn_id = None
        pending_user_id = None
        for message_id, role in rows:
            if role == "user":
                pending_user_id = message_id
            elif role == "assistant" and pending_user_id is not None:
                version_group = str(uuid4())
                result = bind.execute(
                    sa.text(
                        "INSERT INTO copilot_turns "
                        "(conversation_id, parent_turn_id, user_message_id, "
                        "assistant_message_id, version_group, version_number) "
                        "VALUES (:conversation_id, :parent_turn_id, "
                        ":user_message_id, :assistant_message_id, "
                        ":version_group, 1) RETURNING id"
                    ),
                    {
                        "conversation_id": conversation_id,
                        "parent_turn_id": parent_turn_id,
                        "user_message_id": pending_user_id,
                        "assistant_message_id": message_id,
                        "version_group": version_group,
                    },
                )
                parent_turn_id = result.scalar_one()
                pending_user_id = None

        if parent_turn_id is not None:
            bind.execute(
                sa.text(
                    "UPDATE copilot_conversations "
                    "SET active_leaf_turn_id = :turn_id WHERE id = :id"
                ),
                {"turn_id": parent_turn_id, "id": conversation_id},
            )


def downgrade() -> None:
    op.drop_column("copilot_conversations", "active_leaf_turn_id")
    op.drop_index(
        "ix_copilot_turns_parent_turn_id",
        table_name="copilot_turns",
    )
    op.drop_index(
        "ix_copilot_turns_conversation_id",
        table_name="copilot_turns",
    )
    op.drop_table("copilot_turns")
