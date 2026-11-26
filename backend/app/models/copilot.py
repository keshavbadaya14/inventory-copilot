from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, TenantOwned


class CopilotConversation(TenantOwned, BaseModel):
    __tablename__ = "copilot_conversations"
    __table_args__ = (
        Index(
            "ix_copilot_conversations_client_updated",
            "client_id",
            "updated_at",
        ),
    )

    client_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        default="New chat",
    )
    active_leaf_turn_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    messages: Mapped[list["CopilotMessage"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="CopilotMessage.id",
    )
    turns: Mapped[list["CopilotTurn"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="CopilotTurn.id",
    )


class CopilotMessage(TenantOwned, BaseModel):
    __tablename__ = "copilot_messages"
    __table_args__ = (
        CheckConstraint(
            "role IN ('user', 'assistant')",
            name="ck_copilot_messages_role",
        ),
        Index("ix_copilot_messages_conversation_id", "conversation_id"),
    )

    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("copilot_conversations.id", ondelete="CASCADE"),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    conversation: Mapped[CopilotConversation] = relationship(
        back_populates="messages",
    )


class CopilotTurn(TenantOwned, BaseModel):
    __tablename__ = "copilot_turns"
    __table_args__ = (
        UniqueConstraint(
            "version_group",
            "version_number",
            name="uq_copilot_turn_version",
        ),
        Index("ix_copilot_turns_conversation_id", "conversation_id"),
        Index("ix_copilot_turns_parent_turn_id", "parent_turn_id"),
    )

    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("copilot_conversations.id", ondelete="CASCADE"),
        nullable=False,
    )

    parent_turn_id: Mapped[int | None] = mapped_column(
        ForeignKey("copilot_turns.id", ondelete="CASCADE"),
        nullable=True,
    )

    user_message_id: Mapped[int] = mapped_column(
        ForeignKey("copilot_messages.id", ondelete="CASCADE"),
        nullable=False,
    )

    assistant_message_id: Mapped[int] = mapped_column(
        ForeignKey("copilot_messages.id", ondelete="CASCADE"),
        nullable=False,
    )

    version_group: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    conversation: Mapped[CopilotConversation] = relationship(
        back_populates="turns",
    )
