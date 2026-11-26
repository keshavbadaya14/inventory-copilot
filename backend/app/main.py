from fastapi import FastAPI
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.api.auth import router as auth_router
from app.core.auth import get_current_user
from app.api.product import router as product_router
from app.api.warehouse import router as warehouse_router
from app.api.inventory import router as inventory_router
from app.core.exception_handlers import register_exception_handlers
from app.api.inventory_transaction import router as inventory_transaction_router
from app.api.dashboard import router as dashboard_router
from app.api.product_analytics import router as product_analytics_router
from app.api.warehouse_analytics import router as warehouse_analytics_router
from app.api.analytics import router as analytics_router
from app.api.copilot import router as copilot_router

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

@app.get("/")
def root():
    return {
        "message": "Welcome to Inventory Copilot 🚀"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
    }


# Register routers
app.include_router(auth_router)
app.include_router(product_router, dependencies=[Depends(get_current_user)])
app.include_router(warehouse_router, dependencies=[Depends(get_current_user)])
app.include_router(inventory_router, dependencies=[Depends(get_current_user)])
app.include_router(
    inventory_transaction_router,
    dependencies=[Depends(get_current_user)],
)
app.include_router(dashboard_router, dependencies=[Depends(get_current_user)])
app.include_router(
    product_analytics_router,
    dependencies=[Depends(get_current_user)],
)
app.include_router(
    warehouse_analytics_router,
    dependencies=[Depends(get_current_user)],
)
app.include_router(analytics_router, dependencies=[Depends(get_current_user)])
app.include_router(copilot_router, dependencies=[Depends(get_current_user)])
