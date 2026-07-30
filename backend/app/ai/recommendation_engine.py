from app.ai.business_rules import BusinessRules

from app.schemas.copilot import Recommendation


class RecommendationEngine:

    def generate_recommendations(
        self,
        *,
        low_stock_products,
        fast_moving_products,
        slow_moving_products,
        warehouse_analytics,
        total_inventory_value: float,
    ) -> list[Recommendation]:

        recommendations: list[Recommendation] = []

        # ----------------------------
        # Low Stock Rules
        # ----------------------------

        for product in low_stock_products:

            recommendation = BusinessRules.low_stock_rule(

                product_name=product.product_name,

                available_quantity=product.available_quantity,

                reorder_level=product.reorder_level,

            )

            if recommendation:

                recommendations.append(recommendation)

        # ----------------------------
        # Fast Moving Products
        # ----------------------------

        for product in fast_moving_products:

            recommendation = BusinessRules.fast_moving_rule(

                product_name=product.product_name,

                units_moved=product.units_moved,

            )

            if recommendation:

                recommendations.append(recommendation)

        # ----------------------------
        # Dead Stock
        # ----------------------------

        for product in slow_moving_products:

            recommendation = BusinessRules.dead_stock_rule(

                product_name=product.product_name,

                units_moved=product.units_moved,

            )

            if recommendation:

                recommendations.append(recommendation)

        # ----------------------------
        # Warehouse Balance
        # ----------------------------

        for warehouse in warehouse_analytics:

            recommendation = BusinessRules.warehouse_balance_rule(

                warehouse_name=warehouse.warehouse_name,

                total_units=warehouse.total_units,

            )

            if recommendation:

                recommendations.append(recommendation)

        # ----------------------------
        # High Inventory Value
        # ----------------------------

        recommendation = BusinessRules.high_inventory_value_rule(

            inventory_value=total_inventory_value,

        )

        if recommendation:

            recommendations.append(recommendation)

        return self._sort_by_priority(recommendations)

    @staticmethod
    def _sort_by_priority(

        recommendations: list[Recommendation],

    ) -> list[Recommendation]:

        priority_order = {

            "Critical": 0,

            "High": 1,

            "Medium": 2,

            "Low": 3,

        }

        return sorted(

            recommendations,

            key=lambda recommendation: priority_order[
                recommendation.priority.value
            ],

        )