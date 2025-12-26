from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings

from core.config import CHROMA_DIR, TOP_K
from services.embeddings import EmbeddingService


class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False)
        )
        self.embedding_service = EmbeddingService()

    def create_collection(self, document_hash: str) -> chromadb.Collection:
        collection_name = f"doc_{document_hash}"
        try:
            self.client.delete_collection(collection_name)
        except Exception:
            pass
        return self.client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def get_collection(self, document_hash: str) -> Optional[chromadb.Collection]:
        collection_name = f"doc_{document_hash}"
        try:
            return self.client.get_collection(collection_name)
        except Exception:
            return None

    def add_chunks(self, document_hash: str, chunks: List[Dict]) -> int:
        if not chunks:
            return 0

        collection = self.create_collection(document_hash)

        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedding_service.embed_texts(texts)

        ids = [f"chunk_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "chunk_index": chunk["chunk_index"],
                "doc_name": chunk["doc_name"],
                "word_count": chunk["word_count"]
            }
            for chunk in chunks
        ]

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )

        return len(chunks)

    def search(self, document_hash: str, query: str, top_k: int = TOP_K) -> List[Dict]:
        collection = self.get_collection(document_hash)
        if collection is None:
            return []

        query_embedding = self.embedding_service.embed_query(query)

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        search_results = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                search_results.append({
                    "text": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0
                })

        return search_results

    def delete_collection(self, document_hash: str) -> bool:
        collection_name = f"doc_{document_hash}"
        try:
            self.client.delete_collection(collection_name)
            return True
        except Exception:
            return False

    def collection_exists(self, document_hash: str) -> bool:
        return self.get_collection(document_hash) is not None
