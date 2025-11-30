import uuid
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class SessionService:
    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}

    async def create_session(self, user_id: str, metadata: Dict[str, Any] = None) -> str:
        """
        Creates a new session for a user.
        """
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = {
            "user_id": user_id,
            "metadata": metadata or {},
            "history": [],
            "context": {}
        }
        logger.info(f"Created session {session_id} for user {user_id}")
        return session_id

    async def get_session(self, session_id: str) -> Dict[str, Any]:
        """
        Retrieves a session by ID.
        """
        return self._sessions.get(session_id)

    async def update_context(self, session_id: str, key: str, value: Any):
        """
        Updates the context of a session.
        """
        if session_id in self._sessions:
            self._sessions[session_id]["context"][key] = value
            logger.debug(f"Updated context for session {session_id}: {key}")
        else:
            logger.warning(f"Session {session_id} not found")

    async def add_history(self, session_id: str, entry: Any):
        """
        Adds an entry to the session history.
        """
        if session_id in self._sessions:
            self._sessions[session_id]["history"].append(entry)
