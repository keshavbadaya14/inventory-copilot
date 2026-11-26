from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    conversation_id: int | None = None
    edit_turn_id: int | None = None


class ChatMessage(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
    turn_id: int | None = None
    version: int = 1
    version_count: int = 1


class ChatResponse(BaseModel):
    conversation_id: int
    message: ChatMessage
    user_message: ChatMessage | None = None


class ConversationSummary(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationDetail(ConversationSummary):
    messages: list[ChatMessage]
