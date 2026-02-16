import logging
import uuid
from typing import Dict, List

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

logger = logging.getLogger("app.session")


class SessionManager:
    def __init__(self) -> None:
        self._sessions: Dict[str, List[BaseMessage]] = {}

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = []
        logger.info("Session created: %s (active sessions: %d)", session_id, len(self._sessions))
        return session_id

    def exists(self, session_id: str) -> bool:
        return session_id in self._sessions

    def get_messages(self, session_id: str) -> List[BaseMessage]:
        return self._sessions[session_id]

    def add_user_message(self, session_id: str, content: str) -> None:
        self._sessions[session_id].append(HumanMessage(content=content))
        logger.info("Session %s: user message added (%d chars)", session_id[:8], len(content))

    def add_assistant_message(self, session_id: str, content: str) -> None:
        self._sessions[session_id].append(AIMessage(content=content))
        logger.info("Session %s: assistant response stored (%d chars)", session_id[:8], len(content))


session_manager = SessionManager()
