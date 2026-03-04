import uuid
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.db import Document, get_db
from app.services.storage import upload_to_s3
from app.services.embedder import embed_and_store
from app.core.auth import verify_api_key

router = APIRouter()


@router.post("/upload", dependencies=[Depends(verify_api_key)])
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Upload a PDF document.
    - Saves to S3
    - Chunks and embeds content via OpenAI
    - Stores embeddings in PostgreSQL (pgvector)
    """
    if not file.filename.endswith(".pdf"):
        return {"error": "Only PDF files are supported."}

    file_bytes = await file.read()
    document_id = str(uuid.uuid4())

    # Upload raw file to S3
    s3_key = upload_to_s3(file_bytes, file.filename)

    # Save document record
    doc = Document(id=document_id, filename=file.filename, s3_key=s3_key)
    db.add(doc)
    await db.commit()

    # Chunk, embed, and store
    chunk_count = await embed_and_store(file_bytes, document_id, db)

    return {
        "message": "Document uploaded and indexed successfully.",
        "document_id": document_id,
        "filename": file.filename,
        "chunks_indexed": chunk_count,
    }
