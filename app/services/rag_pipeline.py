from typing import Dict, Optional

from services.vector_store import VectorStore
from services.llm import LLMService
from services.chat_history import ChatHistoryManager
from prompts.templates import format_veda_prompt
from core.config import TOP_K


class RAGPipeline:
    def __init__(self):
        self.vector_store = VectorStore()
        self.llm_service = LLMService()
        self.chat_history = ChatHistoryManager()

    def query(
        self,
        document_hash: str,
        question: str,
        session_id: Optional[str] = None
    ) -> Dict:
        if not self.vector_store.collection_exists(document_hash):
            return {
                "success": False,
                "error": "Document not found. Please check the document hash."
            }

        search_results = self.vector_store.search(document_hash, question, TOP_K)

        if not search_results:
            return {
                "success": True,
                "answer": "I couldn't find any relevant information in the document to answer your question.",
                "sources": [],
                "document_name": self._get_doc_name(search_results)
            }

        context = self._build_context(search_results)
        doc_name = self._get_doc_name(search_results)

        if session_id:
            chat_history_str = self.chat_history.get_history_string(session_id)
            self.chat_history.set_doc_name(session_id, doc_name)
        else:
            chat_history_str = "No previous conversation."
            session_id = document_hash

        prompt = format_veda_prompt(
            context=context,
            question=question,
            chat_history=chat_history_str,
            doc_name=doc_name
        )

        answer = self.llm_service.generate_response(prompt)

        if session_id:
            self.chat_history.add_message(session_id, "user", question)
            self.chat_history.add_message(session_id, "assistant", answer)

        sources = [
            {
                "chunk_index": result["metadata"].get("chunk_index", 0),
                "preview": result["text"][:200] + "..." if len(result["text"]) > 200 else result["text"]
            }
            for result in search_results
        ]

        return {
            "success": True,
            "answer": answer,
            "sources": sources,
            "document_name": doc_name,
            "session_id": session_id
        }

    def _build_context(self, search_results: list) -> str:
        context_parts = []
        for i, result in enumerate(search_results, 1):
            context_parts.append(f"[Excerpt {i}]\n{result['text']}")
        return "\n\n".join(context_parts)

    def _get_doc_name(self, search_results: list) -> str:
        if search_results and search_results[0].get("metadata"):
            return search_results[0]["metadata"].get("doc_name", "Unknown Document")
        return "Unknown Document"

    def clear_session(self, session_id: str):
        self.chat_history.clear_history(session_id)
