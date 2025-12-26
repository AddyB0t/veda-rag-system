from typing import List, Optional
from pydantic import BaseModel


class UploadResponse(BaseModel):
    success: bool
    document_hash: Optional[str] = None
    filename: Optional[str] = None
    message: Optional[str] = None
    chunks_created: Optional[int] = None
    total_words: Optional[int] = None
    error: Optional[str] = None
    supported_formats: Optional[List[str]] = None


class ChatRequest(BaseModel):
    document_hash: str
    question: str
    session_id: Optional[str] = None


class SourceInfo(BaseModel):
    chunk_index: int
    preview: str


class ChatResponse(BaseModel):
    success: bool
    answer: Optional[str] = None
    sources: Optional[List[SourceInfo]] = None
    document_name: Optional[str] = None
    session_id: Optional[str] = None
    error: Optional[str] = None


class ClearSessionRequest(BaseModel):
    session_id: str


class ClearSessionResponse(BaseModel):
    success: bool
    message: str
