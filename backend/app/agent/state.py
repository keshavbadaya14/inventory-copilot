from typing import Any, Annotated, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    """
    State carried through the Inventory Copilot LangGraph.

    Messages are accumulated throughout the graph:

        HumanMessage
            ↓
        AIMessage(tool_call)
            ↓
        ToolMessage
            ↓
        AIMessage(final_answer)
    """

    # ---------------------------------------------------------
    # USER INPUT
    # ---------------------------------------------------------

    user_query: str

    conversation_history: list[dict[str, str]]

    # ---------------------------------------------------------
    # LLM CONVERSATION
    # ---------------------------------------------------------

    messages: Annotated[list[Any], add_messages]

    # ---------------------------------------------------------
    # PLANNING
    # ---------------------------------------------------------

    intent: str

    requires_tools: bool

    # ---------------------------------------------------------
    # TOOL EXECUTION
    # ---------------------------------------------------------

    tools_used: list[str]

    observations: list[dict[str, Any]]

    # ---------------------------------------------------------
    # FINAL RESPONSE
    # ---------------------------------------------------------

    final_answer: str

    # ---------------------------------------------------------
    # ERROR HANDLING
    # ---------------------------------------------------------

    error: str | None