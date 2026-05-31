from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

import pandas as pd


@dataclass
class DataSession:
    id: str
    dataframes: dict[str, pd.DataFrame] = field(default_factory=dict)
    metadata: dict[str, dict[str, Any]] = field(default_factory=dict)
    results: dict[str, pd.DataFrame] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, DataSession] = {}

    def create(self) -> DataSession:
        session = DataSession(id=uuid4().hex[:12])
        self._sessions[session.id] = session
        return session

    def get(self, session_id: str) -> DataSession:
        if session_id not in self._sessions:
            raise KeyError(f"Session not found: {session_id}")
        return self._sessions[session_id]

    def get_or_create(self, session_id: str | None) -> DataSession:
        if session_id and session_id in self._sessions:
            return self._sessions[session_id]
        return self.create()


store = SessionStore()
