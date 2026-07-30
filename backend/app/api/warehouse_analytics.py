from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.schemas.warehouse_analytics import (
    WarehouseAnalyticsResponse,
)

from app.services.warehouse_analytics_service import (
    WarehouseAnalyticsService,
)

router = APIRouter(

    prefix="/warehouses",

    tags=["Warehouse Analytics"],

)

@router.get(

    "/{warehouse_id}/analytics",

    response_model=WarehouseAnalyticsResponse,

)
def get_warehouse_analytics(

    warehouse_id: int,

    db: Session = Depends(get_db),

):

    service = WarehouseAnalyticsService(db)

    return service.get_warehouse_analytics(
        warehouse_id
    )