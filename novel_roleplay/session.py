"""
Session management module.

Handles saving, loading, and managing roleplay sessions.
"""

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from .engine import RoleplayEngine
from .novel import Novel
from .character import CharacterManager


@dataclass
class Session:
    """
    Represents a roleplay session.

    Attributes:
        id: Unique session identifier
        name: Human-readable session name
        novel_title: Title of the novel being roleplayed
        engine: The roleplay engine with all state
        created_at: When the session was created
        updated_at: When the session was last updated
        description: Optional session description
    """
    id: str
    name: str
    novel_title: str
    engine: RoleplayEngine
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    description: str = ""

    def update(self) -> None:
        """Mark the session as updated."""
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "novel_title": self.novel_title,
            "engine": self.engine.to_dict(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        """Create a Session from a dictionary."""
        created_at = data.get("created_at")
        updated_at = data.get("updated_at")

        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        if isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)

        return cls(
            id=data["id"],
            name=data["name"],
            novel_title=data["novel_title"],
            engine=RoleplayEngine.from_dict(data["engine"]),
            created_at=created_at or datetime.now(),
            updated_at=updated_at or datetime.now(),
            description=data.get("description", ""),
        )


class SessionManager:
    """
    Manages multiple roleplay sessions.

    Handles saving, loading, listing, and deleting sessions.
    """

    DEFAULT_DIR = Path.home() / ".novel_roleplay" / "sessions"

    def __init__(self, sessions_dir: Optional[Path] = None):
        self.sessions_dir = sessions_dir or self.DEFAULT_DIR
        self._ensure_directory()

    def _ensure_directory(self) -> None:
        """Ensure the sessions directory exists."""
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def _get_session_path(self, session_id: str) -> Path:
        """Get the file path for a session."""
        return self.sessions_dir / f"{session_id}.json"

    def _generate_id(self, name: str) -> str:
        """Generate a unique session ID."""
        # Create a slug from the name
        slug = "".join(c if c.isalnum() else "_" for c in name.lower())
        slug = slug[:30]  # Limit length
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{slug}_{timestamp}"

    def create_session(
        self,
        name: str,
        novel: Novel,
        character_manager: CharacterManager,
        description: str = "",
    ) -> Session:
        """Create a new session."""
        engine = RoleplayEngine(novel, character_manager)
        session_id = self._generate_id(name)

        session = Session(
            id=session_id,
            name=name,
            novel_title=novel.title,
            engine=engine,
            description=description,
        )

        self.save_session(session)
        return session

    def save_session(self, session: Session) -> Path:
        """Save a session to disk."""
        session.update()
        path = self._get_session_path(session.id)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(session.to_dict(), f, indent=2, ensure_ascii=False)

        return path

    def load_session(self, session_id: str) -> Optional[Session]:
        """Load a session by ID."""
        path = self._get_session_path(session_id)

        if not path.exists():
            return None

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return Session.from_dict(data)

    def delete_session(self, session_id: str) -> bool:
        """Delete a session. Returns True if deleted."""
        path = self._get_session_path(session_id)

        if path.exists():
            path.unlink()
            return True
        return False

    def list_sessions(self) -> list[dict]:
        """
        List all available sessions.

        Returns a list of session metadata (without full engine state).
        """
        sessions = []

        for path in self.sessions_dir.glob("*.json"):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                sessions.append({
                    "id": data["id"],
                    "name": data["name"],
                    "novel_title": data["novel_title"],
                    "description": data.get("description", ""),
                    "created_at": data.get("created_at", ""),
                    "updated_at": data.get("updated_at", ""),
                })
            except (json.JSONDecodeError, KeyError):
                # Skip corrupted files
                continue

        # Sort by updated_at, most recent first
        sessions.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return sessions

    def session_exists(self, session_id: str) -> bool:
        """Check if a session exists."""
        return self._get_session_path(session_id).exists()

    def export_session(self, session_id: str, export_path: Path) -> bool:
        """Export a session to a specified path."""
        session = self.load_session(session_id)
        if not session:
            return False

        with open(export_path, "w", encoding="utf-8") as f:
            json.dump(session.to_dict(), f, indent=2, ensure_ascii=False)

        return True

    def import_session(self, import_path: Path) -> Optional[Session]:
        """Import a session from a file."""
        if not import_path.exists():
            return None

        with open(import_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        session = Session.from_dict(data)
        # Generate new ID to avoid conflicts
        session.id = self._generate_id(session.name)
        self.save_session(session)

        return session

    def export_transcript(self, session_id: str, export_path: Path) -> bool:
        """Export just the roleplay transcript as readable text."""
        session = self.load_session(session_id)
        if not session:
            return False

        lines = [
            f"# {session.novel_title}",
            f"## Session: {session.name}",
            f"Created: {session.created_at}",
            "",
            "---",
            "",
        ]

        if session.description:
            lines.append(f"*{session.description}*")
            lines.append("")

        for msg in session.engine.history:
            lines.append(msg.format_display())

        with open(export_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return True
