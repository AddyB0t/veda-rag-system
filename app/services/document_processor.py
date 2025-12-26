from pathlib import Path
from typing import Dict
import shutil

from core.config import UPLOADS_DIR, ALLOWED_EXTENSIONS
from core.security import generate_document_hash
from services.pdf_converter import PDFConverter
from services.ocr_processor import OCRProcessor
from services.chunker import TextChunker
from services.vector_store import VectorStore


class DocumentProcessor:
    def __init__(self):
        self.pdf_converter = PDFConverter()
        self.ocr_processor = OCRProcessor()
        self.chunker = TextChunker()
        self.vector_store = VectorStore()

    def process_document(self, file_content: bytes, filename: str) -> Dict:
        file_ext = Path(filename).suffix.lower()

        if file_ext not in ALLOWED_EXTENSIONS:
            return {
                "success": False,
                "error": f"Unsupported file format: {file_ext}",
                "supported_formats": list(ALLOWED_EXTENSIONS)
            }

        document_hash = generate_document_hash(file_content, filename)

        upload_path = UPLOADS_DIR / f"{document_hash}{file_ext}"
        with open(upload_path, "wb") as f:
            f.write(file_content)

        try:
            if file_ext == ".pdf":
                pdf_path = upload_path
            else:
                pdf_path = self.pdf_converter.convert_to_pdf(upload_path, filename)

            text = self.ocr_processor.extract_text(pdf_path)

            if not text.strip():
                return {
                    "success": False,
                    "error": "Could not extract text from document"
                }

            chunks = self.chunker.chunk_text(text, filename)

            if not chunks:
                return {
                    "success": False,
                    "error": "Document produced no chunks after processing"
                }

            chunks_created = self.vector_store.add_chunks(document_hash, chunks)

            return {
                "success": True,
                "document_hash": document_hash,
                "filename": filename,
                "message": "Document processed and indexed successfully",
                "chunks_created": chunks_created,
                "total_words": sum(chunk["word_count"] for chunk in chunks)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

        finally:
            if upload_path.exists() and file_ext != ".pdf":
                try:
                    upload_path.unlink()
                except Exception:
                    pass
