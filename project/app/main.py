from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api import upload, query
from app.models.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Document Q&A API",
    description="Upload PDFs and ask questions using RAG (Retrieval-Augmented Generation).",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(upload.router)
app.include_router(query.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "AI Document Q&A Backend"}
