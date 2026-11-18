from langchain_core.tools import StructuredTool

from app.agent.tools.tool_registry import ToolRegistry


class InventoryToolAdapter:
    """
    Converts Inventory Copilot's existing database-backed
    tools into LangChain-compatible tools.

    The actual business/database logic remains inside
    the inventory tool classes.

    This adapter only provides the LangChain interface
    required by LangGraph.
    """

    def __init__(
        self,
        registry: ToolRegistry,
    ):
        self.registry = registry

    def get_langchain_tools(self) -> list[StructuredTool]:
        """
        Convert every registered inventory tool into
        a LangChain StructuredTool.
        """

        return [
            StructuredTool.from_function(
                func=tool.execute,
                name=tool.name,
                description=tool.description,
            )
            for tool in self.registry.get_tools()
        ]