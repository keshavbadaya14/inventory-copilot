import asyncio
import importlib
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import UUID

from langchain_core.messages import AIMessage, AIMessageChunk
import pytest

from fastapi import HTTPException
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.agent.arithmetic import calculate_arithmetic_question
from app.agent import graph
from app.agent.tools import inventory_tools
from app.agent.tools.tool_adapter import InventoryToolAdapter
from app.agent.tools.tool_registry import ToolRegistry
from app.api import copilot
from app.models.copilot import CopilotConversation, CopilotMessage, CopilotTurn
from app.models.enums import TransactionType
from app.models.inventory import Inventory
from app.models.inventory_transaction import InventoryTransaction
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.schemas.chat import ChatRequest


@pytest.mark.parametrize(
    ("query", "expected_tool"),
    [
        ("List all warehouses", "WarehouseListTool"),
        ("Print all products", "ProductListTool"),
        (
            "What are our inventory risks right now?",
            "InventoryRiskTool",
        ),
        (
            "Which products are overstocked?",
            "OverstockTool",
        ),
        (
            "Can any stock be transferred between warehouses?",
            "TransferRecommendationTool",
        ),
        (
            "How much inventory value do we have?",
            "InventorySnapshotTool",
        ),
        (
            "Show current stock by warehouse",
            "CurrentStockTool",
        ),
        (
            "Show recent inventory transactions",
            "TransactionActivityTool",
        ),
        (
            "Which products are moving fastest?",
            "AnalyticsOverviewTool",
        ),
        (
            "Which warehouse has the highest inventory value?",
            "AnalyticsOverviewTool",
        ),
        (
            "What needs my attention today?",
            "DashboardOverviewTool",
        ),
        ("How are you?", None),
    ],
)
def test_business_question_routes_to_relevant_tool(query, expected_tool):
    assert graph.select_tool_for_query(query) == expected_tool


def test_transaction_month_is_included_in_the_deterministic_tool_call():
    date_range = graph.extract_transaction_month_range(
        "What are the inventory transactions for July month?",
        now=datetime(2026, 11, 20, tzinfo=timezone.utc),
    )
    assert date_range == (
        datetime(2026, 7, 1, tzinfo=timezone.utc),
        datetime(2026, 8, 1, tzinfo=timezone.utc),
    )

    routed = graph.create_request_router({"TransactionActivityTool"})(
        {
            "user_query": "What are the inventory transactions for July 2026?",
            "conversation_history": [],
        }
    )
    assert routed["messages"][-1].tool_calls[0]["args"] == {
        "start_date": "2026-07-01T00:00:00+00:00",
        "end_date": "2026-08-01T00:00:00+00:00",
    }


def test_tools_have_no_captured_implementation_parameters():
    tools = InventoryToolAdapter(ToolRegistry(object())).get_langchain_tools()

    assert {tool.name for tool in tools} >= {
        "ProductListTool",
        "WarehouseListTool",
        "CurrentStockTool",
        "DashboardOverviewTool",
        "AnalyticsOverviewTool",
        "TransactionActivityTool",
        "InventoryRiskTool",
        "OverstockTool",
    }
    transaction_tool = next(
        tool for tool in tools if tool.name == "TransactionActivityTool"
    )
    assert set(transaction_tool.args) == {"start_date", "end_date"}
    assert all(
        not tool.args
        for tool in tools
        if tool.name != "TransactionActivityTool"
    )


def test_warehouse_list_tool_returns_database_rows():
    engine = create_engine("sqlite://")
    inventory_tools.Warehouse.__table__.create(engine)

    with Session(engine) as db:
        db.add(
            inventory_tools.Warehouse(
                code="WH-N",
                name="North Warehouse",
                city="Leeds",
                state="West Yorkshire",
                country="UK",
                address="1 Market Street",
                is_active=True,
            )
        )
        db.flush()

        result = inventory_tools.WarehouseListTool(db).execute()

    assert result == (
        "Warehouses (1):\n"
        "- North Warehouse (code WH-N) | 1 Market Street, Leeds, "
        "West Yorkshire, UK | active"
    )
    engine.dispose()


def test_transaction_activity_includes_historical_and_requested_month():
    engine = create_engine("sqlite://")
    for model in (
        Product,
        Warehouse,
        Inventory,
        InventoryTransaction,
    ):
        model.__table__.create(engine)

    with Session(engine) as db:
        product = Product(
            sku="JBL-001",
            name="JBL Flip 7",
            category="Electronics",
            unit_price=100,
            reorder_level=5,
            is_active=True,
        )
        warehouse = Warehouse(
            code="WH-DEL",
            name="Delhi Fulfillment Center",
            city="Delhi",
            state="Delhi",
            country="India",
            address="Main Road",
            is_active=True,
        )
        db.add_all([product, warehouse])
        db.flush()

        inventory = Inventory(
            product_id=product.id,
            warehouse_id=warehouse.id,
            quantity=20,
            reserved_quantity=0,
            available_quantity=20,
        )
        db.add(inventory)
        db.flush()

        for day in (13, 25):
            db.add(
                InventoryTransaction(
                    inventory_id=inventory.id,
                    transaction_type=TransactionType.PURCHASE,
                    quantity=5,
                    remarks=f"July {day}",
                    created_at=datetime(2026, 7, day, tzinfo=timezone.utc),
                )
            )
        db.flush()

        tool = next(
            tool
            for tool in InventoryToolAdapter(ToolRegistry(db)).get_langchain_tools()
            if tool.name == "TransactionActivityTool"
        )
        recent = tool.invoke({})
        assert [row["remarks"] for row in recent] == ["July 25", "July 13"]
        july = tool.invoke(
            {
                "start_date": "2026-07-01T00:00:00+00:00",
                "end_date": "2026-08-01T00:00:00+00:00",
            }
        )

    assert [row["remarks"] for row in july] == ["July 25", "July 13"]
    engine.dispose()


def test_branch_migration_backfills_existing_conversations():
    migration = importlib.import_module(
        "migrations.versions.b3928f0d7c12_add_copilot_turn_branches"
    )
    engine = create_engine("sqlite://")

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE TABLE copilot_conversations ("
            "id INTEGER PRIMARY KEY, client_id VARCHAR(36) NOT NULL, "
            "title VARCHAR(200) NOT NULL, created_at DATETIME NOT NULL, "
            "updated_at DATETIME NOT NULL)"
        )
        connection.exec_driver_sql(
            "CREATE TABLE copilot_messages ("
            "id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL, "
            "role VARCHAR(20) NOT NULL, content TEXT NOT NULL, "
            "created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)"
        )
        connection.execute(
            text(
                "INSERT INTO copilot_conversations "
                "(id, client_id, title, created_at, updated_at) "
                "VALUES (1, 'client', 'First prompt', CURRENT_TIMESTAMP, "
                "CURRENT_TIMESTAMP)"
            )
        )
        connection.execute(
            text(
                "INSERT INTO copilot_messages "
                "(id, conversation_id, role, content, created_at, updated_at) "
                "VALUES "
                "(1, 1, 'user', 'First prompt', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP), "
                "(2, 1, 'assistant', 'First answer', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP), "
                "(3, 1, 'user', 'Follow-up', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP), "
                "(4, 1, 'assistant', 'Follow-up answer', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
            )
        )

        with Operations.context(MigrationContext.configure(connection)):
            migration.upgrade()

        turns = connection.execute(
            text(
                "SELECT id, parent_turn_id, user_message_id, assistant_message_id "
                "FROM copilot_turns ORDER BY id"
            )
        ).all()
        active_leaf = connection.execute(
            text(
                "SELECT active_leaf_turn_id FROM copilot_conversations WHERE id = 1"
            )
        ).scalar_one()

    assert [(row.parent_turn_id, row.user_message_id, row.assistant_message_id) for row in turns] == [
        (None, 1, 2),
        (turns[0].id, 3, 4),
    ]
    assert active_leaf == turns[-1].id
    engine.dispose()


def test_dashboard_overview_returns_real_metrics(monkeypatch):
    from app.services.dashboard_service import DashboardService

    class FakeModel:
        def __init__(self, value):
            self.value = value

        def model_dump(self, mode):
            assert mode == "json"
            return self.value

    dashboard = SimpleNamespace(
        summary=FakeModel(
            {
                "inventory_value": 1250,
                "transactions_today": 0,
            }
        ),
        inventory_health=FakeModel({"health_score": 90}),
        warehouse_summary=[],
        alerts=[],
        low_stock_products=[],
        top_products=[],
        recent_transactions=[],
    )
    monkeypatch.setattr(
        DashboardService,
        "get_dashboard",
        lambda _self: dashboard,
    )

    result = inventory_tools.DashboardOverviewTool(object()).execute()

    assert result["summary"] == {"inventory_value": 1250}
    assert result["inventory_health"] == {"health_score": 90}


def test_graph_answers_warehouse_list_from_live_database_rows(monkeypatch):
    class LLMThatMustNotBeCalled:
        def bind_tools(self, _tools):
            return self

        def invoke(self, _messages):
            raise AssertionError(
                "A direct warehouse listing does not need model selection."
            )

    engine = create_engine("sqlite://")
    inventory_tools.Warehouse.__table__.create(engine)
    monkeypatch.setattr(
        graph,
        "get_llm",
        lambda: LLMThatMustNotBeCalled(),
    )

    with Session(engine) as db:
        db.add(
            inventory_tools.Warehouse(
                code="WH-N",
                name="North Warehouse",
                city="Leeds",
                state="West Yorkshire",
                country="UK",
                address="1 Market Street",
                is_active=True,
            )
        )
        db.flush()

        result = graph.build_graph(db).invoke(
            {
                "user_query": "List all warehouses",
                "messages": [],
            }
        )

    assert result["messages"][-1].content == (
        "Warehouses (1):\n"
        "- North Warehouse (code WH-N) | 1 Market Street, Leeds, "
        "West Yorkshire, UK | active"
    )
    engine.dispose()


def test_correction_reuses_the_previous_business_question(monkeypatch):
    executed = []

    class FakeWarehouseTool:
        name = "WarehouseListTool"
        description = "Lists warehouse names."

        def execute(self):
            executed.append(True)
            return "Warehouses (1):\n- North Warehouse | Leeds"

    class FakeRegistry:
        def __init__(self, _db):
            pass

        def get_tools(self):
            return [FakeWarehouseTool()]

    class FakeLLM:
        def __init__(self):
            self.messages = []

        def bind_tools(self, _tools):
            return self

        def invoke(self, messages):
            self.messages = messages
            return AIMessage(content="I checked again: North Warehouse is in Leeds.")

    fake_llm = FakeLLM()
    monkeypatch.setattr(graph, "ToolRegistry", FakeRegistry)
    monkeypatch.setattr(graph, "get_llm", lambda: fake_llm)

    result = graph.build_graph(object()).invoke(
        {
            "user_query": "This is incorrect.",
            "conversation_history": [
                {"role": "user", "content": "List all warehouses"},
                {"role": "assistant", "content": "There are no warehouses."},
            ],
            "messages": [],
        }
    )

    assert executed == [True]
    assert result["messages"][-1].content == (
        "I checked again: North Warehouse is in Leeds."
    )
    assert any(
        getattr(message, "content", "") == "There are no warehouses."
        for message in fake_llm.messages
    )


def test_inventory_risk_tool_combines_evidence_and_reports_truncation(monkeypatch):
    from app.services.dashboard_service import DashboardService

    class FakeTool:
        def __init__(self, _db):
            pass

        def execute(self):
            return [{"current_stock": 0} for _ in range(11)]

    monkeypatch.setattr(
        DashboardService,
        "get_alerts",
        lambda _self: [],
    )
    monkeypatch.setattr(inventory_tools, "LowStockTool", FakeTool)
    monkeypatch.setattr(inventory_tools, "OverstockTool", FakeTool)
    monkeypatch.setattr(inventory_tools, "DeadStockTool", FakeTool)
    monkeypatch.setattr(inventory_tools, "TransferRecommendationTool", FakeTool)

    report = inventory_tools.InventoryRiskTool(object()).execute()

    assert report["counts"] == {
        "low_stock_locations": 11,
        "out_of_stock_locations": 11,
        "overstock_locations": 11,
        "dead_stock_locations": 11,
        "transfer_opportunities": 11,
        "dashboard_alerts": 0,
    }
    assert len(report["examples"]["low_stock"]) == 10
    assert report["truncated"] == {
        "low_stock": True,
        "overstock": True,
        "dead_stock": True,
        "transfers": True,
        "dashboard_alerts": False,
    }


def test_dead_stock_handles_timezone_aware_transaction_dates():
    last_movement = datetime.now(timezone.utc) - timedelta(days=200)
    row = SimpleNamespace(
        product_id=1,
        product_name="Widget",
        sku="W-1",
        category="Parts",
        warehouse_id=2,
        warehouse_name="Central",
        current_stock=4,
        last_movement=last_movement,
    )

    class FakeResult:
        def all(self):
            return [row]

    class FakeSession:
        def execute(self, _statement):
            return FakeResult()

    result = inventory_tools.DeadStockTool(FakeSession()).execute()

    assert result[0]["dead_stock_days"] == 200


def test_graph_allows_small_talk_without_running_a_tool(monkeypatch):
    class FakeLLM:
        def __init__(self):
            self.messages = None

        def bind_tools(self, _tools):
            return self

        def invoke(self, messages):
            self.messages = messages
            return AIMessage(content="I'm doing well, thanks!")

    fake_llm = FakeLLM()
    monkeypatch.setattr(graph, "get_llm", lambda: fake_llm)

    result = graph.build_graph(object()).invoke(
        {
            "user_query": "How are you?",
            "messages": [],
        }
    )

    assert result["messages"][-1].content == "I'm doing well, thanks!"
    assert not result["messages"][-1].tool_calls
    assert "without calling a tool" in fake_llm.messages[0].content


def test_graph_executes_warehouse_list_tool_for_direct_request(monkeypatch):
    executed = []

    class FakeWarehouseTool:
        name = "WarehouseListTool"
        description = "Lists warehouse names."

        def execute(self):
            executed.append(True)
            return "Warehouses (1):\n- North Warehouse | Leeds"

    class FakeRegistry:
        def __init__(self, _db):
            pass

        def get_tools(self):
            return [FakeWarehouseTool()]

    class FakeLLM:
        def bind_tools(self, _tools):
            return self

        def invoke(self, messages):
            raise AssertionError(
                "Catalog listings should use their factual tool result directly."
            )

    fake_llm = FakeLLM()
    monkeypatch.setattr(graph, "ToolRegistry", FakeRegistry)
    monkeypatch.setattr(graph, "get_llm", lambda: fake_llm)

    result = graph.build_graph(object()).invoke(
        {
            "user_query": "List all warehouses",
            "messages": [],
        }
    )

    assert executed == [True]
    assert result["messages"][-1].content == (
        "Warehouses (1):\n- North Warehouse | Leeds"
    )


def test_chat_endpoint_returns_the_frontend_message_shape(monkeypatch):
    class FakeGraph:
        calls = 0

        def invoke(self, state):
            if self.calls == 0:
                assert state["user_query"] == "How are you?"
                assert state["conversation_history"] == []
            else:
                assert state["user_query"] == "That answer is incorrect."
                assert state["conversation_history"] == [
                    {"role": "user", "content": "How are you?"},
                    {"role": "assistant", "content": "I'm doing well, thanks!"},
                ]
            self.calls += 1
            return {
                "messages": [
                    AIMessage(content="I'm doing well, thanks!")
                ]
            }

    fake_graph = FakeGraph()
    monkeypatch.setattr(copilot, "build_graph", lambda _db: fake_graph)
    engine = create_engine("sqlite://")
    CopilotConversation.__table__.create(engine)
    CopilotMessage.__table__.create(engine)
    CopilotTurn.__table__.create(engine)

    with Session(engine) as db:
        response = copilot.chat(
            ChatRequest(message="How are you?"),
            db=db,
            client_id=UUID("c09bb381-506d-489e-9f63-cb195183220f"),
        )
        copilot.chat(
            ChatRequest(
                message="That answer is incorrect.",
                conversation_id=response.conversation_id,
            ),
            db=db,
            client_id=UUID("c09bb381-506d-489e-9f63-cb195183220f"),
        )
        conversation = copilot.get_conversation(
            response.conversation_id,
            db=db,
            client_id=UUID("c09bb381-506d-489e-9f63-cb195183220f"),
        )
        saved_conversations = copilot.list_conversations(
            db=db,
            client_id=UUID("c09bb381-506d-489e-9f63-cb195183220f"),
        )
        other_client_conversations = copilot.list_conversations(
            db=db,
            client_id=UUID("18f51b4e-4e90-4c54-9f6b-1ae25c825b41"),
        )
        with pytest.raises(HTTPException) as not_owner:
            copilot.get_conversation(
                response.conversation_id,
                db=db,
                client_id=UUID("18f51b4e-4e90-4c54-9f6b-1ae25c825b41"),
            )

    assert response.message.role == "assistant"
    assert response.message.content == "I'm doing well, thanks!"
    assert [message.role for message in conversation.messages] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]
    assert conversation.title == "How are you?"
    assert len(saved_conversations) == 1
    assert other_client_conversations == []
    assert not_owner.value.status_code == 404
    engine.dispose()


def test_editing_a_prompt_preserves_and_switches_full_conversation_branches(
    monkeypatch,
):
    class FakeGraph:
        def invoke(self, state):
            return {
                "messages": [
                    AIMessage(content=f"Answer: {state['user_query']}")
                ]
            }

    monkeypatch.setattr(copilot, "build_graph", lambda _db: FakeGraph())
    engine = create_engine("sqlite://")
    CopilotConversation.__table__.create(engine)
    CopilotMessage.__table__.create(engine)
    CopilotTurn.__table__.create(engine)
    client_id = UUID("c09bb381-506d-489e-9f63-cb195183220f")

    with Session(engine) as db:
        first = copilot.chat(
            ChatRequest(message="Original prompt"),
            db=db,
            client_id=client_id,
        )
        original_turn_id = first.user_message.turn_id
        copilot.chat(
            ChatRequest(
                message="Original follow-up",
                conversation_id=first.conversation_id,
            ),
            db=db,
            client_id=client_id,
        )

        edited = copilot.chat(
            ChatRequest(
                message="Edited prompt",
                conversation_id=first.conversation_id,
                edit_turn_id=original_turn_id,
            ),
            db=db,
            client_id=client_id,
        )
        copilot.chat(
            ChatRequest(
                message="Edited follow-up",
                conversation_id=first.conversation_id,
            ),
            db=db,
            client_id=client_id,
        )

        edited_branch = copilot.get_conversation(
            first.conversation_id,
            db=db,
            client_id=client_id,
        )
        original_branch = copilot.select_turn_version(
            first.conversation_id,
            original_turn_id,
            1,
            db=db,
            client_id=client_id,
        )
        selected_edited_branch = copilot.select_turn_version(
            first.conversation_id,
            edited.user_message.turn_id,
            2,
            db=db,
            client_id=client_id,
        )
        copilot.delete_conversation(
            first.conversation_id,
            db=db,
            client_id=client_id,
        )
        deleted_turn_count = db.scalar(
            select(func.count(CopilotTurn.id)).where(
                CopilotTurn.conversation_id == first.conversation_id,
            )
        )

    assert edited.user_message.version == 2
    assert edited.user_message.version_count == 2
    assert [message.content for message in edited_branch.messages] == [
        "Edited prompt",
        "Answer: Edited prompt",
        "Edited follow-up",
        "Answer: Edited follow-up",
    ]
    assert [message.content for message in original_branch.messages] == [
        "Original prompt",
        "Answer: Original prompt",
        "Original follow-up",
        "Answer: Original follow-up",
    ]
    assert [message.content for message in selected_edited_branch.messages] == [
        "Edited prompt",
        "Answer: Edited prompt",
        "Edited follow-up",
        "Answer: Edited follow-up",
    ]
    assert original_branch.messages[0].version == 1
    assert original_branch.messages[0].version_count == 2
    assert deleted_turn_count == 0
    engine.dispose()


def test_streaming_chat_emits_chunks_and_persists_the_complete_answer(monkeypatch):
    class FakeGraph:
        def stream(self, state, stream_mode):
            assert state["user_query"] == "How are you?"
            assert stream_mode == ["messages", "updates"]
            yield "messages", (
                AIMessageChunk(content="I'm doing "),
                {"langgraph_node": "agent"},
            )
            yield "messages", (
                AIMessageChunk(content="well, thanks!"),
                {"langgraph_node": "agent"},
            )
            yield "updates", {
                "agent": {
                    "messages": [
                        AIMessage(content="I'm doing well, thanks!")
                    ]
                }
            }

    monkeypatch.setattr(copilot, "build_graph", lambda _db: FakeGraph())
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    CopilotConversation.__table__.create(engine)
    CopilotMessage.__table__.create(engine)
    CopilotTurn.__table__.create(engine)
    client_id = UUID("c09bb381-506d-489e-9f63-cb195183220f")

    async def read_stream(body_iterator):
        return b"".join([part async for part in body_iterator]).decode()

    with Session(engine) as db:
        response = copilot.chat_stream(
            ChatRequest(message="How are you?"),
            db=db,
            client_id=client_id,
        )
        body = asyncio.run(read_stream(response.body_iterator))
        events = [json.loads(line) for line in body.splitlines()]
        conversation = copilot.get_conversation(
            events[-1]["response"]["conversation_id"],
            db=db,
            client_id=client_id,
        )

    assert [event["content"] for event in events if event["type"] == "chunk"] == [
        "I'm doing ",
        "well, thanks!",
    ]
    assert events[-1]["type"] == "done"
    assert events[-1]["response"]["message"]["content"] == (
        "I'm doing well, thanks!"
    )
    assert [message.content for message in conversation.messages] == [
        "How are you?",
        "I'm doing well, thanks!",
    ]
    engine.dispose()


def test_arithmetic_answers_are_exact_and_reject_non_arithmetic_input():
    assert calculate_arithmetic_question("What is 1517*2454?") == "3,722,718"
    assert calculate_arithmetic_question("Calculate 2 + 3 * 4") == "14"
    assert calculate_arithmetic_question(
        "What is __import__('os').system('whoami')?"
    ) is None


def test_chat_rechecks_arithmetic_corrections_from_saved_history():
    engine = create_engine("sqlite://")
    CopilotConversation.__table__.create(engine)
    CopilotMessage.__table__.create(engine)
    CopilotTurn.__table__.create(engine)
    client_id = UUID("c09bb381-506d-489e-9f63-cb195183220f")

    with Session(engine) as db:
        first = copilot.chat(
            ChatRequest(message="What is 1517*2454?"),
            db=db,
            client_id=client_id,
        )
        second = copilot.chat(
            ChatRequest(
                message="This is incorrect.",
                conversation_id=first.conversation_id,
            ),
            db=db,
            client_id=client_id,
        )

        conversation = copilot.get_conversation(
            first.conversation_id,
            db=db,
            client_id=client_id,
        )

    assert first.message.content == "1517×2454 = 3,722,718."
    assert second.message.content == "I rechecked that calculation: 1517×2454 = 3,722,718."
    assert len(conversation.messages) == 4
    engine.dispose()
