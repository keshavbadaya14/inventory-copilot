import json
import logging
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterator
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessage
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.agent.arithmetic import (
    calculate_arithmetic_question,
    extract_arithmetic_expression,
)
from app.agent.graph import build_graph, is_correction_query
from app.database.session import get_db
from app.models.copilot import CopilotConversation, CopilotMessage, CopilotTurn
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

logger = logging.getLogger(__name__)


@dataclass
class PreparedChat:
    conversation: CopilotConversation
    history: list[dict[str, str]]
    user_message: str
    existing_messages: list[CopilotMessage]
    user_record: CopilotMessage
    parent_turn_id: int | None
    version_group: str
    version_number: int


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


def _turns_for_conversation(
    db: Session,
    conversation_id: int,
) -> list[CopilotTurn]:
    return db.scalars(
        select(CopilotTurn)
        .where(CopilotTurn.conversation_id == conversation_id)
        .order_by(CopilotTurn.id)
    ).all()


def _turn_path(
    turns: list[CopilotTurn],
    leaf_turn_id: int | None,
) -> list[CopilotTurn]:
    turns_by_id = {turn.id: turn for turn in turns}
    path: list[CopilotTurn] = []
    seen: set[int] = set()
    current_id = leaf_turn_id
    while current_id is not None and current_id not in seen:
        seen.add(current_id)
        turn = turns_by_id.get(current_id)
        if turn is None:
            break
        path.append(turn)
        current_id = turn.parent_turn_id
    path.reverse()
    return path


def _messages_for_turns(
    db: Session,
    turns: list[CopilotTurn],
) -> list[CopilotMessage]:
    message_ids = [
        message_id
        for turn in turns
        for message_id in (turn.user_message_id, turn.assistant_message_id)
    ]
    if not message_ids:
        return []

    messages_by_id = {
        message.id: message
        for message in db.scalars(
            select(CopilotMessage).where(CopilotMessage.id.in_(message_ids))
        ).all()
    }
    return [
        messages_by_id[message_id]
        for message_id in message_ids
        if message_id in messages_by_id
    ]


def _active_branch_messages(
    db: Session,
    conversation: CopilotConversation,
) -> list[CopilotMessage]:
    turns = _turns_for_conversation(db, conversation.id)
    path = _turn_path(turns, conversation.active_leaf_turn_id)
    if path:
        return _messages_for_turns(db, path)

    return db.scalars(
        select(CopilotMessage)
        .where(CopilotMessage.conversation_id == conversation.id)
        .order_by(CopilotMessage.id)
    ).all()


def _chat_message(
    message: CopilotMessage,
    turn: CopilotTurn | None = None,
    version_count: int = 1,
) -> ChatMessage:
    return ChatMessage(
        id=str(message.id),
        role=message.role,
        content=message.content,
        created_at=message.created_at,
        turn_id=turn.id if turn else None,
        version=turn.version_number if turn else 1,
        version_count=version_count,
    )


def _conversation_detail(
    db: Session,
    conversation: CopilotConversation,
) -> ConversationDetail:
    turns = _turns_for_conversation(db, conversation.id)
    path = _turn_path(turns, conversation.active_leaf_turn_id)
    version_counts = Counter(turn.version_group for turn in turns)
    messages_by_id = {
        message.id: message
        for message in _messages_for_turns(db, path)
    }

    if path:
        messages = [
            _chat_message(
                messages_by_id[message_id],
                turn,
                version_counts[turn.version_group],
            )
            for turn in path
            for message_id in (turn.user_message_id, turn.assistant_message_id)
            if message_id in messages_by_id
        ]
    else:
        messages = [
            _chat_message(message)
            for message in db.scalars(
                select(CopilotMessage)
                .where(CopilotMessage.conversation_id == conversation.id)
                .order_by(CopilotMessage.id)
            ).all()
        ]

    return ConversationDetail(
        **_conversation_summary(conversation).model_dump(),
        messages=messages,
    )


def _latest_leaf(
    selected_turn: CopilotTurn,
    turns: list[CopilotTurn],
) -> CopilotTurn:
    children: dict[int, list[CopilotTurn]] = {}
    for turn in turns:
        if turn.parent_turn_id is not None:
            children.setdefault(turn.parent_turn_id, []).append(turn)

    leaves = [selected_turn]
    latest = selected_turn
    while leaves:
        current = leaves.pop()
        descendants = children.get(current.id, [])
        if not descendants:
            if current.id > latest.id:
                latest = current
        else:
            leaves.extend(descendants)
    return latest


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


def _prepare_chat(
    request: ChatRequest,
    db: Session,
    client_id: UUID,
) -> PreparedChat:
    if not request.message.strip():
        raise HTTPException(
            status_code=422,
            detail="Message must not be empty.",
        )

    if request.edit_turn_id is not None and request.conversation_id is None:
        raise HTTPException(
            status_code=422,
            detail="An edited prompt must belong to a conversation.",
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

    existing_messages = _active_branch_messages(db, conversation)
    parent_turn_id = conversation.active_leaf_turn_id
    version_group = str(uuid4())
    version_number = 1
    history_messages = existing_messages

    if request.edit_turn_id is not None:
        target_turn = db.scalar(
            select(CopilotTurn).where(
                CopilotTurn.id == request.edit_turn_id,
                CopilotTurn.conversation_id == conversation.id,
            )
        )
        if target_turn is None:
            raise HTTPException(status_code=404, detail="Prompt not found.")

        turns = _turns_for_conversation(db, conversation.id)
        parent_turn_id = target_turn.parent_turn_id
        history_messages = _messages_for_turns(
            db,
            _turn_path(turns, parent_turn_id),
        )
        version_group = target_turn.version_group
        version_number = (
            db.scalar(
                select(func.max(CopilotTurn.version_number)).where(
                    CopilotTurn.version_group == version_group,
                )
            )
            or target_turn.version_number
        ) + 1

    user_message = request.message.strip()
    user_record = CopilotMessage(
        conversation_id=conversation.id,
        role="user",
        content=user_message,
    )
    db.add(user_record)
    return PreparedChat(
        conversation=conversation,
        history=_history_for_agent(history_messages),
        user_message=user_message,
        existing_messages=existing_messages,
        user_record=user_record,
        parent_turn_id=parent_turn_id,
        version_group=version_group,
        version_number=version_number,
    )


def _save_assistant_response(
    db: Session,
    prepared: PreparedChat,
    answer: str,
) -> ChatResponse:
    conversation = prepared.conversation
    if not prepared.existing_messages:
        conversation.title = " ".join(prepared.user_message.split())[:200]
    conversation.updated_at = datetime.now(timezone.utc)
    assistant_message = CopilotMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
    )
    db.add(assistant_message)
    db.flush()
    turn = CopilotTurn(
        conversation_id=conversation.id,
        parent_turn_id=prepared.parent_turn_id,
        user_message_id=prepared.user_record.id,
        assistant_message_id=assistant_message.id,
        version_group=prepared.version_group,
        version_number=prepared.version_number,
    )
    db.add(turn)
    db.flush()
    conversation.active_leaf_turn_id = turn.id
    version_count = db.scalar(
        select(func.count(CopilotTurn.id)).where(
            CopilotTurn.version_group == turn.version_group,
        )
    ) or 1
    db.commit()
    db.refresh(conversation)
    db.refresh(prepared.user_record)
    db.refresh(assistant_message)

    return ChatResponse(
        conversation_id=conversation.id,
        user_message=_chat_message(
            prepared.user_record,
            turn,
            version_count,
        ),
        message=_chat_message(
            assistant_message,
            turn,
            version_count,
        ),
    )


def _graph_answer_stream(
    graph: Any,
    state: dict[str, Any],
) -> Iterator[tuple[str, str]]:
    streamed_answer = ""
    final_answer = ""

    for mode, payload in graph.stream(
        state,
        stream_mode=["messages", "updates"],
    ):
        if mode == "messages":
            message, metadata = payload
            if metadata.get("langgraph_node") != "agent":
                continue
            content = _content_text(message.content)
            if content:
                streamed_answer += content
                yield "chunk", content
        elif mode == "updates":
            agent_update = payload.get("agent", {})
            messages = agent_update.get("messages", [])
            if not messages:
                continue
            message = messages[-1]
            if not isinstance(message, AIMessage) or message.tool_calls:
                continue

            final_answer = _content_text(message.content).strip()
            normalized_stream = streamed_answer.strip()
            if final_answer and final_answer != normalized_stream:
                remainder = (
                    final_answer[len(normalized_stream):]
                    if final_answer.startswith(normalized_stream)
                    else final_answer
                )
                if remainder:
                    yield "chunk", remainder
                streamed_answer = final_answer

    yield "final", final_answer or streamed_answer.strip()


def _stream_event(event_type: str, **data: Any) -> bytes:
    return (
        json.dumps({"type": event_type, **data}, ensure_ascii=False) + "\n"
    ).encode("utf-8")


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
    return _conversation_detail(db, conversation)


@router.post(
    "/conversations/{conversation_id}/turns/{turn_id}/versions/{version_number}/select",
    response_model=ConversationDetail,
)
def select_turn_version(
    conversation_id: int,
    turn_id: int,
    version_number: int,
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> ConversationDetail:
    conversation = _get_conversation(db, conversation_id, client_id)
    turns = _turns_for_conversation(db, conversation.id)
    anchor_turn = next(
        (turn for turn in turns if turn.id == turn_id),
        None,
    )
    if anchor_turn is None:
        raise HTTPException(status_code=404, detail="Prompt version not found.")

    selected_turn = next(
        (
            turn
            for turn in turns
            if turn.version_group == anchor_turn.version_group
            and turn.version_number == version_number
        ),
        None,
    )
    if selected_turn is None:
        raise HTTPException(status_code=404, detail="Prompt version not found.")

    conversation.active_leaf_turn_id = _latest_leaf(
        selected_turn,
        turns,
    ).id
    db.commit()
    return _conversation_detail(db, conversation)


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
    prepared = _prepare_chat(
        request,
        db,
        client_id,
    )

    answer = _arithmetic_answer(prepared.user_message, prepared.history)
    if answer is None:
        result = build_graph(db).invoke(
            {
                "user_query": prepared.user_message,
                "conversation_history": prepared.history,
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

    return _save_assistant_response(db, prepared, answer)


@router.post("/chat/stream")
def chat_stream(
    request: ChatRequest,
    db: Session = Depends(get_db),
    client_id: UUID = Header(alias="X-Copilot-Client-ID"),
) -> StreamingResponse:
    prepared = _prepare_chat(
        request,
        db,
        client_id,
    )

    def generate() -> Iterator[bytes]:
        try:
            answer = _arithmetic_answer(
                prepared.user_message,
                prepared.history,
            )
            if answer is not None:
                yield _stream_event("chunk", content=answer)
            else:
                result_chunks = _graph_answer_stream(
                    build_graph(db),
                    {
                        "user_query": prepared.user_message,
                        "conversation_history": prepared.history,
                        "messages": [],
                    },
                )
                answer = ""
                for event_type, content in result_chunks:
                    if event_type == "chunk":
                        yield _stream_event("chunk", content=content)
                    else:
                        answer = content

            if not answer:
                raise RuntimeError("The copilot did not produce a response.")

            response = _save_assistant_response(db, prepared, answer)
            yield _stream_event("done", response=response.model_dump(mode="json"))
        except Exception:
            db.rollback()
            logger.exception("Copilot streaming request failed.")
            yield _stream_event(
                "error",
                message="The copilot could not complete your request.",
            )

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
