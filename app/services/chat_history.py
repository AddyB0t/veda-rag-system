from typing import Dict, List, Optional
from collections import defaultdict
import time


class ChatHistoryManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._histories = defaultdict(list)
            cls._instance._doc_names = {}
            cls._instance._timestamps = {}
        return cls._instance

    def add_message(self, session_id: str, role: str, content: str):
        self._histories[session_id].append({
            "role": role,
            "content": content
        })
        self._timestamps[session_id] = time.time()

    def get_history(self, session_id: str, max_messages: int = 10) -> List[Dict]:
        history = self._histories.get(session_id, [])
        return history[-max_messages:] if len(history) > max_messages else history

    def get_history_string(self, session_id: str, max_messages: int = 10) -> str:
        history = self.get_history(session_id, max_messages)
        if not history:
            return "No previous conversation."

        formatted = []
        for msg in history:
            role = "User" if msg["role"] == "user" else "Assistant"
            formatted.append(f"{role}: {msg['content']}")

        return "\n".join(formatted)

    def set_doc_name(self, session_id: str, doc_name: str):
        self._doc_names[session_id] = doc_name

    def get_doc_name(self, session_id: str) -> str:
        return self._doc_names.get(session_id, "Unknown Document")

    def clear_history(self, session_id: str):
        if session_id in self._histories:
            del self._histories[session_id]
        if session_id in self._doc_names:
            del self._doc_names[session_id]
        if session_id in self._timestamps:
            del self._timestamps[session_id]

    def cleanup_old_sessions(self, max_age_hours: int = 24):
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600

        sessions_to_remove = []
        for session_id, timestamp in self._timestamps.items():
            if current_time - timestamp > max_age_seconds:
                sessions_to_remove.append(session_id)

        for session_id in sessions_to_remove:
            self.clear_history(session_id)
