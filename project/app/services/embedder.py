import io
import uuid
from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from openai import OpenAI
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.models.db import DocumentChunk
from app.core.config import settings

client = OpenAI(api_key=settings.openai_api_key)

splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF file."""
    reader = PdfReader(io.BytesIO(file_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Get OpenAI embeddings for a list of text chunks."""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts,
    )
    return [item.embedding for item in response.data]


async def embed_and_store(file_bytes: bytes, document_id: str, db: AsyncSession):
    """Extract, chunk, embed, and store document chunks in PostgreSQL."""
    raw_text = extract_text_from_pdf(file_bytes)
    chunks = splitter.split_text(raw_text)

    if not chunks:
        return 0

    embeddings = get_embeddings(chunks)

    db_chunks = [
        DocumentChunk(
            document_id=document_id,
            chunk_text=chunk,
            embedding=embedding,
        )
        for chunk, embedding in zip(chunks, embeddings)
    ]

    db.add_all(db_chunks)
    await db.commit()

    return len(chunks)
