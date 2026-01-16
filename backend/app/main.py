"""
FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api import health, transactions, decisions
from app.db.mongodb import connect_to_mongodb, close_mongodb_connection
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    await connect_to_mongodb()
    yield
    # Shutdown
    await close_mongodb_connection()


# Create FastAPI application
app = FastAPI(
    title="FraudGuard API",
    description="Real-time fraud detection system with Human-in-the-Loop",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(decisions.router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FraudGuard API",
        "version": "1.0.0",
        "docs": "/docs"
    }
