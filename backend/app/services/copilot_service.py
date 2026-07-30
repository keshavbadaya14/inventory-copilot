from sqlalchemy.orm import Session

from app.ai.recommendation_engine import (
    RecommendationEngine,
)

from app.repositories.copilot_repository import (
    CopilotRepository,
)

from app.schemas.copilot import (
    CopilotResponse,
)

from app.schemas.copilot_metrics import (
    CopilotContext,
)


class CopilotService:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.repository = CopilotRepository(db)

        self.engine = RecommendationEngine()

    def get_recommendations(
        self,
    ) -> CopilotResponse:

        # -----------------------------------
        # Collect Business Context
        # -----------------------------------

        context = CopilotContext(

            inventory_snapshot=
                self.repository.get_inventory_snapshot(),

            inventory_health=
                self.repository.get_inventory_health(),

            low_stock_products=
                self.repository.get_low_stock_products(),

            transfer_candidates=
                self.repository.get_transfer_candidates(),

            dead_stock_products=
                self.repository.get_dead_stock_products(),

        )

        # -----------------------------------
        # AI Recommendation Engine
        # -----------------------------------

        return self.engine.generate_recommendations(
            context
        )