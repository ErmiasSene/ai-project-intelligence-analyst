"""Document ingestion endpoint — split PDFs/text and embed.
Note: router is registered in main.py (not here) to avoid circular imports.
"""
import io
import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from app.rag.vector_store import add_documents

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])

splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No filename")

    content = await file.read()
    text = ""

    if file.filename.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            logger.exception("PDF parse error")
            raise HTTPException(400, f"PDF parse error: {e}")
    else:
        text = content.decode("utf-8", errors="ignore")

    if not text.strip():
        raise HTTPException(400, "Document is empty")

    docs = [Document(page_content=text, metadata={"source": file.filename})]
    chunks = splitter.split_documents(docs)
    chunk_texts = [c.page_content for c in chunks]

    add_documents(document_name=file.filename, chunks=chunk_texts,
                  metadata={"source": file.filename})
    logger.info(f"Ingested {len(chunk_texts)} chunks from {file.filename}")
    return {"filename": file.filename, "chunks": len(chunk_texts)}