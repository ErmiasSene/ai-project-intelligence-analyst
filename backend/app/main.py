"""FastAPI application entrypoint."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings, logger
from app.database.database import init_db
from app.api import projects, chat
from app.rag import ingest  # noqa: F401  (exposes router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up — initializing database")
    init_db()
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="AI Project Intelligence Analyst",
    version="1.1.0",
    description="AI-native SaaS PoC: deterministic analytics + Groq LLM reasoning + RAG + agents (MySQL).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(chat.router)
app.include_router(ingest.router)  # ← registered here (no circular import)


@app.get("/health")
def health():
    return {"status": "ok", "model": settings.groq_model, "db": "mysql"}