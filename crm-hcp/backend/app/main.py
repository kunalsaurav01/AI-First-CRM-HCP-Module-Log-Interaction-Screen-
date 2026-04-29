"""
CRM HCP Module – FastAPI Application Entry Point
=================================================
Run with:
    uvicorn app.main:app --reload --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from app.db.database import create_tables
from app.routers import hcp_router, interaction_router, agent_router
from app.db.seed import seed_demo_data

load_dotenv()

app = FastAPI(
    title="AI-First CRM – HCP Module",
    description=(
        "Healthcare Professional CRM system with LangGraph AI agent. "
        "Supports logging interactions via structured form or conversational AI chat."
    ),
    version="1.0.0",
    docs_url="/docs",
)

# ──────────────────────────── CORS Configuration ─────────────────────────────
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────── Startup / Shutdown ──────────────────────────────

@app.on_event("startup")
async def on_startup():
    """Initialize database tables and seed demo data."""
    create_tables()
    seed_demo_data()
    print("✅ Database initialized and demo data seeded.")


# ─────────────────────────────── Routers ─────────────────────────────────────

app.include_router(hcp_router.router)
app.include_router(interaction_router.router)
app.include_router(agent_router.router)


# ──────────────────────────── Health Check ───────────────────────────────────

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": "CRM HCP Module",
        "version": "1.0.0",
    }


@app.get("/", tags=["System"])
def root():
    return {
        "message": "AI-First CRM HCP Module API",
        "docs": "/docs",
        "health": "/health",
    }
