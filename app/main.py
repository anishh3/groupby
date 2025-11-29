"""
FastAPI application entry point
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import engine, Base
from app.config import settings
from app.services.ai_agent import deal_monitor_agent

# Import all models to ensure they're registered
from app.models import Deal, UserIntent, SettlementEvent, RefundEvent

# Import routers
from app.api import vendors, users, auth

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown"""
    # Startup
    logger.info("Starting GroupBuy API...")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized")
    
    # Start AI agent
    import asyncio
    agent_task = asyncio.create_task(deal_monitor_agent.start())
    logger.info("AI Agent started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down GroupBuy API...")
    await deal_monitor_agent.stop()
    agent_task.cancel()
    try:
        await agent_task
    except asyncio.CancelledError:
        pass
    logger.info("Shutdown complete")


app = FastAPI(
    title="GroupBuy API",
    description="Agentic AI-powered Group-Buying Platform",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(vendors.router, prefix=settings.API_V1_PREFIX)
app.include_router(users.router, prefix=settings.API_V1_PREFIX)

# Import os for file checks
import os

# Serve index (login/signup) - must be before static mount
@app.get("/")
async def index():
    """Serve the index/login page"""
    if os.path.exists("static/index.html"):
        return FileResponse("static/index.html", media_type="text/html")
    return {
        "message": "GroupBuy API",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs"
    }

# Serve dashboard
@app.get("/dashboard")
async def dashboard():
    """Serve the dashboard HTML"""
    if os.path.exists("static/dashboard.html"):
        return FileResponse("static/dashboard.html", media_type="text/html")
    return {"message": "Dashboard not found. Please ensure static/dashboard.html exists."}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

# Mount static files (must be last to not override routes)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")
