from app.schemas.copilot import (
    Recommendation,
    Priority,
    RecommendationCategory,
)


class BusinessRules:
    """
    Contains all business decision rules used by the AI Copilot.

    These methods analyze inventory data and generate actionable
    recommendations for warehouse managers.
    """

    @staticmethod
    def low_stock_rule(
        *,
        product_name: str,
        available_quantity: int,
        reorder_level: int,
    ) -> Recommendation | None:

        if available_quantity >= reorder_level:
            return None

        shortage = reorder_level - available_quantity

        return Recommendation(

            title=f"Reorder {product_name}",

            description=(
                f"{product_name} is below its reorder level."
            ),

            priority=Priority.CRITICAL,

            category=RecommendationCategory.PROCUREMENT,

            recommendation=(
                f"Purchase at least {shortage} additional units."
            ),

            expected_impact=(
                "Prevent stockouts and avoid lost sales."
            ),

            confidence=0.98,

        )

    @staticmethod
    def dead_stock_rule(
        *,
        product_name: str,
        units_moved: int,
    ) -> Recommendation | None:

        if units_moved > 0:
            return None

        return Recommendation(

            title=f"Dead Stock Detected: {product_name}",

            description=(
                "No inventory movement detected."
            ),

            priority=Priority.HIGH,

            category=RecommendationCategory.COST,

            recommendation=(
                "Consider discounting, bundling, or stopping procurement."
            ),

            expected_impact=(
                "Reduce holding costs and free warehouse space."
            ),

            confidence=0.95,

        )

    @staticmethod
    def fast_moving_rule(
        *,
        product_name: str,
        units_moved: int,
    ) -> Recommendation | None:

        if units_moved < 50:
            return None

        return Recommendation(

            title=f"Increase Stock: {product_name}",

            description=(
                "Product demand is significantly higher than average."
            ),

            priority=Priority.HIGH,

            category=RecommendationCategory.INVENTORY,

            recommendation=(
                "Increase safety stock and procurement quantity."
            ),

            expected_impact=(
                "Meet future demand and avoid stockouts."
            ),

            confidence=0.92,

        )

    @staticmethod
    def warehouse_balance_rule(
        *,
        warehouse_name: str,
        total_units: int,
    ) -> Recommendation | None:

        if total_units < 50:
            return None

        return Recommendation(

            title=f"Review Inventory Allocation ({warehouse_name})",

            description=(
                "Warehouse stores a large amount of inventory."
            ),

            priority=Priority.MEDIUM,

            category=RecommendationCategory.WAREHOUSE,

            recommendation=(
                "Evaluate transferring stock to lower-utilized warehouses."
            ),

            expected_impact=(
                "Improve warehouse utilization and reduce logistics cost."
            ),

            confidence=0.85,

        )

    @staticmethod
    def high_inventory_value_rule(
        *,
        inventory_value: float,
    ) -> Recommendation | None:

        if inventory_value < 10_000_000:
            return None

        return Recommendation(

            title="Large Capital Locked in Inventory",

            description=(
                "Inventory value exceeds the defined threshold."
            ),

            priority=Priority.MEDIUM,

            category=RecommendationCategory.RISK,

            recommendation=(
                "Review procurement strategy and optimize stock levels."
            ),

            expected_impact=(
                "Reduce capital blockage and improve cash flow."
            ),

            confidence=0.88,

        )