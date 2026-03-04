from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.db import get_db
from app.services.rag import answer_question
from app.services.cache import get_cached_answer, set_cached_answer
from app.core.auth import verify_api_key

router = APIRouter()


class QueryRequest(BaseModel):
    question: str


@router.post("/query", dependencies=[Depends(verify_api_key)])
async def query_document(
    body: QueryRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Ask a natural language question about uploaded documents.
    - Checks Redis cache first (fast path)
    - Falls back to RAG pipeline if not cached
    - Stores result in Redis for future requests
    """
    question = body.question.strip()

    if not question:
        return {"error": "Question cannot be empty."}

    # Cache check
    cached = await get_cached_answer(question)
    if cached:
        return {"answer": cached, "cached": True, "sources": []}

    # RAG pipeline
    result = await answer_question(question, db)

    # Store in cache
    await set_cached_answer(question, result["answer"])

    return {**result, "cached": False}
