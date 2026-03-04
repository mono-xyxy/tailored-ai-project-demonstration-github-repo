from openai import OpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.config import settings

client = OpenAI(api_key=settings.openai_api_key)

SYSTEM_PROMPT = """You are a helpful assistant that answers questions based strictly on the provided document context.
If the answer is not in the context, say "I couldn't find that in the document."
Be concise and accurate."""


async def get_relevant_chunks(question: str, db: AsyncSession, top_k: int = 4) -> list[str]:
    """Find the top-k most similar chunks using pgvector cosine similarity."""
    # Embed the question
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=[question],
    )
    question_embedding = response.data[0].embedding

    # pgvector cosine similarity search
    result = await db.execute(
        text("""
            SELECT chunk_text
            FROM document_chunks
            ORDER BY embedding <=> CAST(:embedding AS vector)
            LIMIT :top_k
        """),
        {"embedding": str(question_embedding), "top_k": top_k},
    )
    rows = result.fetchall()
    return [row[0] for row in rows]


async def answer_question(question: str, db: AsyncSession) -> dict:
    """Full RAG pipeline: retrieve relevant chunks, then generate an answer."""
    chunks = await get_relevant_chunks(question, db)

    if not chunks:
        return {"answer": "No documents found. Please upload a document first.", "sources": []}

    context = "\n\n---\n\n".join(chunks)

    completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        temperature=0.2,
        max_tokens=512,
    )

    answer = completion.choices[0].message.content.strip()
    return {"answer": answer, "sources": chunks[:2]}  # return top 2 source excerpts
