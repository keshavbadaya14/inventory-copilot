from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException
from langchain_core.messages import AIMessage
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agent.arithmetic import (
    calculate_arithmetic_question,
    extract_arithmetic_expression,
)
from app.agent.graph import build_graph, is_correction_query
from app.database.session import get_db
from app.models.copilot import CopilotConversation, CopilotMessage
from app.schemas.chat import (
    ChatMessage,
    ChatRequest,
    ChatResponse,
    ConversationDetail,
    ConversationSummary,
)


router = APIRouter(
    prefix="/api/copilot",
    tags=["Copilot"],
)


def _content_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            item["text"]
            for item in content
            if isinstance(item, dict)
            and isinstance(item.get("text"), str)
        )
    return ""


def _conversation_summary(
    conversation: CopilotConversation,
) -> ConversationSummary:
    return ConversationSummary(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


def _get_conversation(
    db: Session,
    conversation_id: int,
    client_id: UUID,
) -> CopilotConversation:
    conversation = db.scalar(
        select(CopilotConversation).where(
            CopilotConversation.id == conversation_id,
            CopilotConversation.client_id == str(client_id),
        )
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conversation


def _history_for_agent(messages: list[CopilotMessage]) -> list[dict[str, str]]:
    return [
        {"role": message.role, "content": message.content}
        for message in messages[-20:]
    ]


def _arithmetic_answer(
    message: str,
    history: list[dict[str, str]],
) -> str | None:
    result = calculate_arithmetic_question(message)
    expression = extract_arithmetic_expression(message)

    if result is not None and expression is not None:
        return f"{expression.replace('*', '×').replace('/', '÷')} = {result}."

    if is_correction_query(message):
        for turn in reversed(history):
            if turn.get("role") != "user":
                continue
            result = calculate_arithmetic_question(turn["content"])
            expression = extract_arithmetic_expression(turn["content"])
            if result is not None and expression is not None:
                return (
                    "I rechecked that calculation: "
                    f"{expression.replace('*', '×').replace('/', '÷')} = "
                    f"{result}."
                )
            break

    return None


@router.get("/conversations", response_model=list[ConversationSummary])
def list_conversations(
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> list[ConversationSummary]:
    conversations = db.scalars(
        select(CopilotConversation)
        .where(CopilotConversation.client_id == str(client_id))
        .order_by(
            CopilotConversation.updated_at.desc(),
            CopilotConversation.id.desc(),
        )
    ).all()
    return [_conversation_summary(conversation) for conversation in conversations]


@router.post(
    "/conversations",
    response_model=ConversationSummary,
    status_code=201,
)
def create_conversation(
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> ConversationSummary:
    conversation = CopilotConversation(client_id=str(client_id), title="New chat")
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return _conversation_summary(conversation)


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetail,
)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> ConversationDetail:
    conversation = _get_conversation(db, conversation_id, client_id)
    messages = db.scalars(
        select(CopilotMessage)
        .where(CopilotMessage.conversation_id == conversation.id)
        .order_by(CopilotMessage.id)
    ).all()
    return ConversationDetail(
        **_conversation_summary(conversation).model_dump(),
        messages=[
            ChatMessage(
                id=str(message.id),
                role=message.role,
                content=message.content,
                created_at=message.created_at,
            )
            for message in messages
        ],
    )


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> None:
    conversation = _get_conversation(db, conversation_id, client_id)
    db.delete(conversation)
    db.commit()


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> ChatResponse:
    if not request.message.strip():
        raise HTTPException(
            status_code=422,
            detail="Message must not be empty.",
        )

    if request.conversation_id is None:
        conversation = CopilotConversation(
            client_id=str(client_id),
            title="New chat",
        )
        db.add(conversation)
        db.flush()
    else:
        conversation = _get_conversation(
            db,
            request.conversation_id,
            client_id,
        )

    stored_messages = db.scalars(
        select(CopilotMessage)
        .where(CopilotMessage.conversation_id == conversation.id)
        .order_by(CopilotMessage.id)
    ).all()
    history = _history_for_agent(stored_messages)
    user_message = request.message.strip()
    db.add(
        CopilotMessage(
            conversation_id=conversation.id,
            role="user",
            content=user_message,
        )
    )

    answer = _arithmetic_answer(user_message, history)
    if answer is None:
        result = build_graph(db).invoke(
            {
                "user_query": user_message,
                "conversation_history": history,
                "messages": [],
            }
        )

        answer = ""
        for message in reversed(result.get("messages", [])):
            if isinstance(message, AIMessage) and not message.tool_calls:
                answer = _content_text(message.content).strip()
                if answer:
                    break

    if not answer:
        raise HTTPException(
            status_code=502,
            detail="The copilot did not produce a response.",
        )

    if not any(message.role == "user" for message in stored_messages):
        conversation.title = " ".join(user_message.split())[:200]
    conversation.updated_at = datetime.now(timezone.utc)
    assistant_message = CopilotMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
    )
    db.add(assistant_message)
    db.commit()
    db.refresh(conversation)
    db.refresh(assistant_message)

    return ChatResponse(
        conversation_id=conversation.id,
        message=ChatMessage(
            id=str(assistant_message.id),
            role="assistant",
            content=assistant_message.content,
            created_at=assistant_message.created_at,
        ),
    )
