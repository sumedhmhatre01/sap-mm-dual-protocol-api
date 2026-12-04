from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import settings
from app.api.rest.router import rest_router
from app.api.odata.router import odata_router
from app.utils.logger import logger

from app.middleware.exception_handler import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("SAP MM Dual Protocol API starting.")
    logger.info("Environment: %s", settings.APP_ENV)

    yield

    logger.info("SAP MM Dual Protocol API shutting down.")


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "SAP Material Management simulation API " "supporting REST HTTPS and OData V2."
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
)


# Register centralized exception handlers
app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    Exception,
    general_exception_handler,
)


# Register REST API routes
app.include_router(
    rest_router,
    prefix=settings.API_PREFIX,
)

# Register OData V2 routes
app.include_router(
    odata_router,
    prefix=settings.ODATA_PREFIX,
)


@app.get("/", tags=["Health"])
def root():
    logger.info("Root health endpoint accessed.")

    return {
        "message": settings.APP_NAME,
        "status": "Running",
        "version": settings.APP_VERSION,
    }


@app.get("/health", tags=["Health"])
def health_check():
    logger.info("Health check endpoint accessed.")

    return {
        "status": "Healthy",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
    }
