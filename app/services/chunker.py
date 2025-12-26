from typing import List, Dict
from core.config import CHUNK_SIZE, CHUNK_OVERLAP


class TextChunker:
    def __init__(self, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_text(self, text: str, doc_name: str) -> List[Dict]:
        if not text.strip():
            return []

        paragraphs = self._split_into_paragraphs(text)
        chunks = []
        current_chunk = []
        current_length = 0

        for para in paragraphs:
            para_words = para.split()
            para_length = len(para_words)

            if current_length + para_length <= self.chunk_size:
                current_chunk.append(para)
                current_length += para_length
            else:
                if current_chunk:
                    chunk_text = "\n".join(current_chunk)
                    chunks.append(self._create_chunk_dict(chunk_text, len(chunks), doc_name))

                if para_length > self.chunk_size:
                    sub_chunks = self._split_long_paragraph(para)
                    for sub in sub_chunks:
                        chunks.append(self._create_chunk_dict(sub, len(chunks), doc_name))
                    current_chunk = []
                    current_length = 0
                else:
                    overlap_text = self._get_overlap_text(current_chunk)
                    if overlap_text:
                        current_chunk = [overlap_text, para]
                        current_length = len(overlap_text.split()) + para_length
                    else:
                        current_chunk = [para]
                        current_length = para_length

        if current_chunk:
            chunk_text = "\n".join(current_chunk)
            chunks.append(self._create_chunk_dict(chunk_text, len(chunks), doc_name))

        return chunks

    def _split_into_paragraphs(self, text: str) -> List[str]:
        lines = text.split('\n')
        paragraphs = []
        current_para = []

        for line in lines:
            stripped = line.strip()
            if stripped:
                current_para.append(stripped)
            elif current_para:
                paragraphs.append(" ".join(current_para))
                current_para = []

        if current_para:
            paragraphs.append(" ".join(current_para))

        return paragraphs

    def _split_long_paragraph(self, para: str) -> List[str]:
        words = para.split()
        chunks = []
        start = 0

        while start < len(words):
            end = min(start + self.chunk_size, len(words))
            chunk = " ".join(words[start:end])
            chunks.append(chunk)
            start = end - self.overlap if end < len(words) else end

        return chunks

    def _get_overlap_text(self, paragraphs: List[str]) -> str:
        if not paragraphs:
            return ""

        full_text = " ".join(paragraphs)
        words = full_text.split()

        if len(words) <= self.overlap:
            return full_text

        return " ".join(words[-self.overlap:])

    def _create_chunk_dict(self, text: str, index: int, doc_name: str) -> Dict:
        return {
            "text": text,
            "chunk_index": index,
            "doc_name": doc_name,
            "word_count": len(text.split())
        }
