from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.services.analytics_service import (
    AnalyticsService,
)

from app.schemas.analytics import (
    AnalyticsResponse,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get(
    "",
    response_model=AnalyticsResponse,
)
def get_analytics(
    db: Session = Depends(get_db),
):
    """
    Returns analytics and business intelligence metrics.
    """

    service = AnalyticsService(db)

    return service.get_analytics()