from fastapi import APIRouter, HTTPException

from api.schemas import (
    ChatRequest,
    ChatResponse,
    ClearSessionRequest,
    ClearSessionResponse
)
from services.rag_pipeline import RAGPipeline

router = APIRouter()
rag_pipeline = RAGPipeline()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.document_hash:
        raise HTTPException(status_code=400, detail="Document hash is required")

    if not request.question:
        raise HTTPException(status_code=400, detail="Question is required")

    if len(request.question) > 2000:
        raise HTTPException(status_code=400, detail="Question too long. Maximum 2000 characters")

    result = rag_pipeline.query(
        document_hash=request.document_hash,
        question=request.question,
        session_id=request.session_id
    )

    return ChatResponse(**result)


@router.post("/clear-session", response_model=ClearSessionResponse)
async def clear_session(request: ClearSessionRequest):
    if not request.session_id:
        raise HTTPException(status_code=400, detail="Session ID is required")

    rag_pipeline.clear_session(request.session_id)

    return ClearSessionResponse(
        success=True,
        message=f"Session {request.session_id} cleared successfully"
    )


@router.get("/check-document/{document_hash}")
async def check_document(document_hash: str):
    exists = rag_pipeline.vector_store.collection_exists(document_hash)
    return {
        "exists": exists,
        "document_hash": document_hash
    }
