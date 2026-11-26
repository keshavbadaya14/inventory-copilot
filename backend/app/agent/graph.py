import calendar
import json
import re
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import StructuredTool

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from app.agent.llm import get_llm
from app.agent.state import AgentState
from app.agent.tools.tool_adapter import InventoryToolAdapter
from app.agent.tools.tool_registry import ToolRegistry


# =========================================================
# SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
You are Inventory Copilot, an AI assistant for inventory
management.

You have access to tools that query the company's actual
inventory database.

The database is the source of truth.

------------------------------------------------------------
WHEN TO USE TOOLS
------------------------------------------------------------

You MUST use the appropriate inventory tool when the user asks
about actual company inventory data.

Examples:

- current inventory
- current stock
- stock levels
- low stock
- shortages
- stock-outs
- dead stock
- inventory risks
- inventory health
- inventory value
- warehouses
- transfers
- reorder decisions
- inventory analysis
- inventory recommendations
- current business metrics
- today's inventory

Do NOT answer these questions using generic inventory
knowledge.

For ordinary conversation, greetings, and questions unrelated
to company data, respond naturally without calling a tool.

------------------------------------------------------------
AVAILABLE TOOLS
------------------------------------------------------------

InventorySnapshotTool:
Returns the current inventory snapshot.

LowStockTool:
Finds products whose available stock is below their
reorder level.

DeadStockTool:
Finds products with no recent inventory movement.

TransferRecommendationTool:
Finds possible inventory transfers between warehouses.

CurrentStockTool:
Shows stock by product and warehouse, including reserved and
available quantities.

DashboardOverviewTool:
Returns dashboard KPIs, health, alerts, warehouse summaries,
and recent transactions.

AnalyticsOverviewTool:
Returns purchase/sales trends and product, warehouse, and
category analytics.

TransactionActivityTool:
Returns recent inventory transactions.

InventoryRiskTool:
Summarizes current low-stock, overstock, out-of-stock,
dead-stock, transfer, and dashboard-alert risks.

OverstockTool:
Finds product and warehouse locations with stock above twice
their reorder level.

ProductListTool:
Lists the products in the company catalog.

WarehouseListTool:
Lists the company's warehouses.

------------------------------------------------------------
RULES
------------------------------------------------------------

1. Use tools whenever actual company inventory data is needed.

2. Choose the most appropriate tool for the question.

3. You may call multiple tools when necessary.

4. Never invent database values.

5. Never claim that a tool returned information that it did
   not return.

6. Base recommendations on actual tool results.

7. When a tool result is present, answer from its actual data.

8. If a data tool returns no records, say that no matching data
   was found. Do not substitute a generic list of capabilities.

9. Do not expose chain-of-thought.

10. Give concise, business-oriented answers.

11. If the available tools cannot answer a question, clearly
    say what information is unavailable.
"""

_MONTH_NUMBERS = {
    name.casefold(): month
    for month, name in enumerate(calendar.month_name)
    if name
}
_MONTH_NUMBERS.update(
    {
        name.casefold(): month
        for month, name in enumerate(calendar.month_abbr)
        if name
    }
)
_MONTH_NUMBERS["sept"] = 9
_MONTH_PATTERN = re.compile(
    r"\b("
    + "|".join(sorted(_MONTH_NUMBERS, key=len, reverse=True))
    + r")\b(?:\s+month)?(?:\s*,?\s*(?:of\s+)?(20\d{2}))?\b",
    re.IGNORECASE,
)


def extract_transaction_month_range(
    query: str,
    now: datetime | None = None,
) -> tuple[datetime, datetime] | None:
    """Return a UTC half-open range for a month named in the query."""
    match = _MONTH_PATTERN.search(query)
    if match is None:
        return None

    month = _MONTH_NUMBERS[match.group(1).casefold()]
    reference = now or datetime.now(timezone.utc)
    year = (
        int(match.group(2))
        if match.group(2)
        else reference.year if month <= reference.month else reference.year - 1
    )
    next_month = month % 12 + 1
    next_year = year + (month // 12)
    return (
        datetime(year, month, 1, tzinfo=timezone.utc),
        datetime(next_year, next_month, 1, tzinfo=timezone.utc),
    )


def select_tool_for_query(query: str) -> str | None:
    """Choose a database tool deterministically for clear business questions."""
    normalized = " ".join(query.casefold().split())

    if re.search(
        r"\b(analytics|trend|fast moving|slow moving|fastest|slowest|"
        r"top moving|top (?:\d+ )?(?:products?|warehouses?|categories?)|"
        r"largest|smallest|category analytics|category distribution|"
        r"category performance|compare warehouses|warehouse performance|"
        r"value by warehouse)\b",
        normalized,
    ):
        return "AnalyticsOverviewTool"

    if re.search(r"\b(inventory risk|risks?)\b", normalized):
        return "InventoryRiskTool"

    if re.search(
        r"\b(overstock(?:ed)?|excess stock|surplus stock)\b",
        normalized,
    ):
        return "OverstockTool"

    if re.search(
        r"\b(low stock|out of stock|stockout|shortages?|reorder|"
        r"dead stock|stale stock|no recent movement|no movement|"
        r"not moved|haven't moved|hasn't moved|reserved stock)\b",
        normalized,
    ):
        return "InventoryRiskTool"

    if re.search(
        r"\b(highest|lowest|most|least|best|worst)\b",
        normalized,
    ) and re.search(r"\b(products?|warehouses?|categories?)\b", normalized):
        return "AnalyticsOverviewTool"

    if re.search(
        r"\b(transfer(?:s|red|ring)?|move stock|rebalance stock)\b",
        normalized,
    ):
        return "TransferRecommendationTool"

    if re.search(
        r"\b(transactions?|movement history|recent movement|"
        r"purchases?|sales?|returns?|adjustments?|damaged stock)\b",
        normalized,
    ):
        return "TransactionActivityTool"

    if re.search(
        r"\b(dashboard|overview|what needs (?:my )?attention|"
        r"business metrics|today's summary|today summary)\b",
        normalized,
    ):
        return "DashboardOverviewTool"

    stock_question = re.search(
        r"\b(stock|inventory|available quantity|reserved quantity|"
        r"on hand|units by|where is .+ stocked)\b",
        normalized,
    )
    if stock_question:
        if re.search(
            r"\b(total|overall|value|worth|how much|summary|snapshot)\b",
            normalized,
        ):
            return "InventorySnapshotTool"
        return "CurrentStockTool"

    list_request = re.search(
        r"\b(list|show|display|print|fetch|get|what are|which are)\b",
        normalized,
    )
    if list_request and re.search(
        r"\b(warehouses?|locations?)\b",
        normalized,
    ):
        return "WarehouseListTool"

    if list_request and re.search(r"\bproducts?\b", normalized):
        return "ProductListTool"

    if re.search(r"\b(products?|warehouses?|locations?)\b", normalized):
        return (
            "WarehouseListTool"
            if re.search(r"\b(warehouses?|locations?)\b", normalized)
            else "ProductListTool"
        )

    return None


def is_catalog_listing_query(query: str) -> bool:
    normalized = " ".join(query.casefold().split())
    return bool(
        re.search(
            r"\b(list|show|display|print|fetch|get all|give me a list|"
            r"what are|which are|what products do we have|"
            r"what warehouses do we have|which warehouses do we have)\b",
            normalized,
        )
    )


def is_correction_query(query: str) -> bool:
    normalized = " ".join(query.casefold().split())
    return bool(
        re.search(
            r"\b(wrong|incorrect|not right|not correct|check again|"
            r"recheck|recalculate|that is false|that's false)\b",
            normalized,
        )
    )


def create_request_router(
    available_tools: set[str],
):
    """Route explicit data questions to their tool before asking the LLM."""

    def request_router(state: AgentState) -> dict[str, Any]:
        history = state.get("conversation_history", [])
        routing_query = state["user_query"]
        if is_correction_query(routing_query):
            routing_query = next(
                (
                    turn["content"]
                    for turn in reversed(history)
                    if turn.get("role") == "user"
                ),
                routing_query,
            )

        messages = [SystemMessage(content=SYSTEM_PROMPT)]
        for turn in history:
            if turn.get("role") == "user":
                messages.append(HumanMessage(content=turn["content"]))
            elif turn.get("role") == "assistant":
                messages.append(AIMessage(content=turn["content"]))
        messages.append(HumanMessage(content=state["user_query"]))

        tool_name = select_tool_for_query(routing_query)
        if tool_name not in available_tools:
            return {"intent": "", "messages": messages}

        tool_args = {}
        if tool_name == "TransactionActivityTool":
            month_range = extract_transaction_month_range(routing_query)
            if month_range:
                tool_args = {
                    "start_date": month_range[0].isoformat(),
                    "end_date": month_range[1].isoformat(),
                }

        messages.append(
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": tool_name,
                        "args": tool_args,
                        "id": uuid4().hex,
                        "type": "tool_call",
                    }
                ],
            )
        )
        return {
            "intent": tool_name,
            "messages": messages,
        }

    return request_router


def route_after_request(state: AgentState) -> str:
    if state.get("intent"):
        return "tools"
    return "agent"


# =========================================================
# TOOL ADAPTER
# =========================================================

def create_langchain_tools(
    registry: ToolRegistry,
) -> list[StructuredTool]:
    """
    Convert the existing Inventory Copilot tools into
    LangChain tools.
    """

    return InventoryToolAdapter(registry).get_langchain_tools()


# =========================================================
# AGENT NODE FACTORY
# =========================================================

def create_agent_node(
    tools: list[StructuredTool],
):
    """
    Create the agent node with the available inventory tools.
    """

    llm = get_llm()

    llm_with_tools = llm.bind_tools(
        tools
    )

    def agent_node(
        state: AgentState,
    ) -> dict[str, Any]:

        messages = list(
            state.get(
                "messages",
                [],
            )
        )

        if state.get("intent") in {
            "ProductListTool",
            "WarehouseListTool",
        } and is_catalog_listing_query(state["user_query"]):
            for message in reversed(messages):
                if isinstance(message, ToolMessage):
                    return {
                        "messages": [
                            AIMessage(content=str(message.content))
                        ]
                    }

        # -------------------------------------------------
        # First invocation
        # -------------------------------------------------

        if not messages:

            messages = [
                SystemMessage(
                    content=SYSTEM_PROMPT
                ),
                HumanMessage(
                    content=state["user_query"]
                ),
            ]

        # -------------------------------------------------
        # Invoke LLM
        # -------------------------------------------------

        response = llm_with_tools.invoke(
            messages
        )

        return {
            "messages": [
                response
            ]
        }

    return agent_node


def create_tool_node(
    tools: list[StructuredTool],
):
    """Execute database tools sequentially on the request's DB-session thread."""
    tools_by_name = {
        tool.name: tool
        for tool in tools
    }

    def execute_tools(state: AgentState) -> dict[str, Any]:
        messages = state.get("messages", [])
        if not messages or not isinstance(messages[-1], AIMessage):
            raise RuntimeError("Tool execution requires an AI tool-call message.")

        tool_messages = []
        for tool_call in messages[-1].tool_calls:
            tool_name = tool_call["name"]
            tool = tools_by_name.get(tool_name)
            if tool is None:
                raise ValueError(f"Unknown inventory tool: {tool_name}")

            result = tool.invoke(tool_call["args"])
            content = (
                result
                if isinstance(result, str)
                else json.dumps(result, ensure_ascii=False, default=str)
            )
            tool_messages.append(
                ToolMessage(
                    content=content,
                    name=tool_name,
                    tool_call_id=tool_call["id"],
                )
            )

        return {"messages": tool_messages}

    return execute_tools


# =========================================================
# ROUTER
# =========================================================

def route_after_agent(
    state: AgentState,
):
    """
    Route to ToolNode when the LLM requests a tool.
    Otherwise finish.
    """

    messages = state.get(
        "messages",
        [],
    )

    if not messages:
        return END

    last_message = messages[-1]

    if isinstance(
        last_message,
        AIMessage,
    ):

        if last_message.tool_calls:

            return "tools"

    return END


# =========================================================
# GRAPH
# =========================================================

def build_graph(
    db,
):
    """
    Build and compile the Inventory Copilot graph.

    Flow:

        START
          ↓
        AGENT
          ↓
        ┌───────────────┐
        │ tool requested│
        └───────┬───────┘
                ↓
              TOOLS
                ↓
              AGENT
                ↓
             FINAL
    """

    # -----------------------------------------------------
    # Create registry
    # -----------------------------------------------------

    registry = ToolRegistry(
        db
    )

    # -----------------------------------------------------
    # Convert internal tools to LangChain tools
    # -----------------------------------------------------

    tools = create_langchain_tools(
        registry
    )

    # -----------------------------------------------------
    # Create ToolNode
    # -----------------------------------------------------

    tool_node = create_tool_node(tools)
    available_tools = {
        tool.name
        for tool in registry.get_tools()
    }

    # -----------------------------------------------------
    # Create graph
    # -----------------------------------------------------

    graph = StateGraph(
        AgentState
    )

    # -----------------------------------------------------
    # Agent
    # -----------------------------------------------------

    graph.add_node(
        "request_router",
        create_request_router(available_tools),
    )

    # -----------------------------------------------------
    # Intentional tool routing for clear data questions
    # -----------------------------------------------------

    graph.add_node(
        "agent",
        create_agent_node(
            tools
        ),
    )

    # -----------------------------------------------------
    # Tools
    # -----------------------------------------------------

    graph.add_node(
        "tools",
        tool_node,
    )

    # -----------------------------------------------------
    # START → REQUEST ROUTER
    # -----------------------------------------------------

    graph.add_edge(
        START,
        "request_router",
    )

    graph.add_conditional_edges(
        "request_router",
        route_after_request,
        {
            "tools": "tools",
            "agent": "agent",
        },
    )

    # -----------------------------------------------------
    # AGENT → TOOLS / END
    # -----------------------------------------------------

    graph.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools": "tools",
            END: END,
        },
    )

    # -----------------------------------------------------
    # TOOLS → AGENT
    # -----------------------------------------------------

    graph.add_edge(
        "tools",
        "agent",
    )

    # -----------------------------------------------------
    # Compile
    # -----------------------------------------------------

    return graph.compile()