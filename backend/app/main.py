from fastapi import FastAPI
from app.config.settings import settings
from app.api.product import router as product_router
from app.api.warehouse import router as warehouse_router
from app.api.inventory import router as inventory_router
from app.core.exception_handlers import register_exception_handlers
from app.api.inventory_transaction import router as inventory_transaction_router

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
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
app.include_router(product_router)
app.include_router(warehouse_router)
app.include_router(inventory_router)
app.include_router(inventory_transaction_router)