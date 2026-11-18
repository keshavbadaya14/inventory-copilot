from sqlalchemy.orm import Session

from app.agent.tools.inventory_tools import (
    AnalyticsOverviewTool,
    CurrentStockTool,
    DashboardOverviewTool,
    DeadStockTool,
    InventoryRiskTool,
    InventorySnapshotTool,
    LowStockTool,
    OverstockTool,
    ProductListTool,
    TransferRecommendationTool,
    TransactionActivityTool,
    WarehouseListTool,
)


class ToolRegistry:
    """
    Central registry for Inventory Copilot tools.

    The registry creates all database-backed tools using
    the current SQLAlchemy session and provides access to them.
    """

    def __init__(self, db: Session):

        self._tools = [
            ProductListTool(db),
            WarehouseListTool(db),
            CurrentStockTool(db),
            DashboardOverviewTool(db),
            AnalyticsOverviewTool(db),
            TransactionActivityTool(db),
            InventorySnapshotTool(db),
            LowStockTool(db),
            OverstockTool(db),
            DeadStockTool(db),
            TransferRecommendationTool(db),
            InventoryRiskTool(db),
        ]

        self._tools_by_name = {
            tool.name: tool
            for tool in self._tools
        }

    def get_tool(self, tool_name: str):
        """
        Return a registered tool by name.
        """

        return self._tools_by_name.get(tool_name)

    def get_tools(self):
        """
        Return all registered tool instances.
        """

        return list(self._tools)

    def list_tools(self) -> list[str]:
        """
        Return the names of all registered tools.
        """

        return list(self._tools_by_name.keys())

    def get_descriptions(self) -> str:
        """
        Return descriptions of all registered tools.
        """

        return "\n".join(
            f"{tool.name}: {tool.description}"
            for tool in self._tools
        )