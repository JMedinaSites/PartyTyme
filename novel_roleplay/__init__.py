"""
Novel Roleplay Assistant - A tool for writers to roleplay their novels.

This package allows writers to define their novel's world, characters, and setting,
then engage in interactive roleplay sessions where the system takes on the role
of the world and supporting characters.
"""

from .novel import Novel, World
from .character import Character, CharacterManager
from .engine import RoleplayEngine
from .session import Session, SessionManager

__version__ = "1.0.0"
__all__ = [
    "Novel",
    "World",
    "Character",
    "CharacterManager",
    "RoleplayEngine",
    "Session",
    "SessionManager",
]
