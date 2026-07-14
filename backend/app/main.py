from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analysis import router as analysis_router
from app.api.edit import router as edit_router
from app.api.parcels import router as parcels_router

from app.core.config import (
    API_DESCRIPTION,
    API_TITLE,
    API_VERSION,
)

from app.services.data_loader import loader


# ---------------------------------------------------------------------
# Application Lifespan
# ---------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup and shutdown events.
    """

    # Force GIS datasets to be loaded during startup.
    _ = loader

    yield

    # Future cleanup logic


# ---------------------------------------------------------------------
# FastAPI Application
# ---------------------------------------------------------------------

app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION,
    lifespan=lifespan,
)

# ---------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------
# API Routers
# ---------------------------------------------------------------------

app.include_router(
    parcels_router,
    prefix="/api",
)

app.include_router(
    analysis_router,
    prefix="/api",
)

app.include_router(
    edit_router,
    prefix="/api",
)

# ---------------------------------------------------------------------
# Health Check
# ---------------------------------------------------------------------

@app.get(
    "/health",
    tags=["Health"],
)
async def health_check():
    """
    Health check endpoint.
    """

    return {
        "status": "healthy",
        "service": API_TITLE,
        "version": API_VERSION,
    }


# ---------------------------------------------------------------------
# Root Endpoint
# ---------------------------------------------------------------------

@app.get(
    "/",
    tags=["Root"],
)
async def root():
    """
    Root endpoint.
    """

    return {
        "message": API_TITLE,
        "docs": "/docs",
        "health": "/health",
        "version": API_VERSION,
    }