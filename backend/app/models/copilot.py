from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class CopilotConversation(BaseModel):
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

    messages: Mapped[list["CopilotMessage"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="CopilotMessage.id",
    )


class CopilotMessage(BaseModel):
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
