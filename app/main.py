"""
GitHub Cloud Connector — FastAPI application entry point.

Run with:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import router

app = FastAPI(
    title="GitHub Cloud Connector",
    description=(
        "A lightweight REST API that connects to the GitHub API, "
        "enabling you to list repositories, manage issues, fetch commits, "
        "and create pull requests — all through a clean, authenticated interface."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow cross-origin requests for development / front-end integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all API routes
app.include_router(router, prefix="/api")


@app.get("/", tags=["Root"])
async def root():
    """Welcome route with quick links to documentation."""
    return {
        "message": "GitHub Cloud Connector is running 🚀",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/health",
    }
