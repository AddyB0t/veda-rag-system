from fastapi import APIRouter, UploadFile, File, HTTPException

from api.schemas import UploadResponse
from services.document_processor import DocumentProcessor
from core.config import ALLOWED_EXTENSIONS

router = APIRouter()
document_processor = DocumentProcessor()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    file_content = await file.read()

    if len(file_content) == 0:
        raise HTTPException(status_code=400, detail="Empty file")

    if len(file_content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 50MB")

    result = document_processor.process_document(file_content, file.filename)

    return UploadResponse(**result)


@router.get("/supported-formats")
async def get_supported_formats():
    return {
        "formats": list(ALLOWED_EXTENSIONS),
        "description": {
            ".pdf": "PDF documents",
            ".doc": "Microsoft Word (legacy)",
            ".docx": "Microsoft Word",
            ".txt": "Plain text files",
            ".csv": "Comma-separated values",
            ".xlsx": "Microsoft Excel",
            ".xls": "Microsoft Excel (legacy)",
            ".png": "PNG images",
            ".jpg": "JPEG images",
            ".jpeg": "JPEG images",
            ".tiff": "TIFF images",
            ".bmp": "Bitmap images"
        }
    }
