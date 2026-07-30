from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.product import (
    DuplicateSKUError,
    ProductNotFoundError,
    ProductHasInventoryError
)

from app.exceptions.warehouse import (
    DuplicateWarehouseCodeError,
    WarehouseNotFoundError,
    WarehouseHasInventoryError
)

from app.exceptions.inventory import (
    InventoryAlreadyExistsError,
    InventoryNotFoundError,
    InvalidInventoryQuantityError
)

from app.exceptions.inventory_transaction import (
    InsufficientStockError,
    InvalidTransactionError,
)

def register_exception_handlers(app: FastAPI):
    """
    Register all custom exception handlers.
    """

    # Product 
    @app.exception_handler(DuplicateSKUError)
    async def duplicate_sku_handler(
        request: Request,
        exc: DuplicateSKUError,
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": str(exc),
            },
        )

    @app.exception_handler(ProductNotFoundError)
    async def product_not_found_handler(
        request: Request,
        exc: ProductNotFoundError,
    ):
        return JSONResponse(
            status_code=404,
            content={
                "detail": str(exc),
            },
        )
    
    @app.exception_handler(ProductHasInventoryError)
    async def product_has_inventory_handler(
        request: Request,
        exc: ProductHasInventoryError,
    ):
        return JSONResponse(
            status_code=409,
            content={
                "detail": str(exc),
            },
        )
    
    # Warehouse
    @app.exception_handler(DuplicateWarehouseCodeError)
    async def duplicate_warehouse_code_handler(request: Request, exc: DuplicateWarehouseCodeError):

        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )


    @app.exception_handler(WarehouseNotFoundError)
    async def warehouse_not_found_handler(request: Request, exc: WarehouseNotFoundError):

        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )
    
    @app.exception_handler(WarehouseHasInventoryError)
    async def warehouse_has_inventory_handler(
        request: Request,
        exc: WarehouseHasInventoryError,
    ):

        return JSONResponse(
            status_code=409,
            content={
                "detail": str(exc),
            },
        )
    
    # Inventory
    @app.exception_handler(InventoryAlreadyExistsError)
    async def inventory_exists_handler(request: Request, exc: InventoryAlreadyExistsError,):

        return JSONResponse(
            status_code=409,
            content={
                "detail": str(exc)
            },
        )
    
    @app.exception_handler(InventoryNotFoundError)
    async def inventory_not_found_handler(request: Request, exc: InventoryNotFoundError,):

        return JSONResponse(
            status_code=404,
            content={
                "detail": str(exc)
            },
        )
    
    
    @app.exception_handler(InvalidInventoryQuantityError)
    async def invalid_inventory_quantity_handler(request: Request, exc: InvalidInventoryQuantityError,):

        return JSONResponse(
            status_code=400,
            content={
                "detail": str(exc)
            },
        )
    
    # Transaction

    @app.exception_handler(InsufficientStockError)
    async def insufficient_stock_handler(request, exc):

        return JSONResponse(
            status_code=400,
            content={
                "detail": str(exc),
            },
        )
    
    @app.exception_handler(InvalidTransactionError)
    async def invalid_transaction_handler(request, exc):

        return JSONResponse(
            status_code=400,
            content={
                "detail": str(exc),
            },
        )