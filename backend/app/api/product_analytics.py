from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.services.product_analytics_service import (
    ProductAnalyticsService,
)

from app.schemas.product_analytics import (
    ProductAnalyticsResponse,
)

router = APIRouter(

    prefix="/products",

    tags=["Product Analytics"],

)

@router.get(

    "/{product_id}/analytics",

    response_model=ProductAnalyticsResponse,

)

def get_product_analytics(

    product_id: int,

    db: Session = Depends(get_db),

):

    service = ProductAnalyticsService(db)

    return service.get_product_analytics(
        product_id
    )