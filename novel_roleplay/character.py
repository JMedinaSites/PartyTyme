"""
Character management module.

Defines Character class and CharacterManager for handling novel characters.
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class CharacterRole(Enum):
    """Character role types."""
    PROTAGONIST = "protagonist"
    ANTAGONIST = "antagonist"
    DEUTERAGONIST = "deuteragonist"  # Secondary main character
    LOVE_INTEREST = "love_interest"
    MENTOR = "mentor"
    SIDEKICK = "sidekick"
    ALLY = "ally"
    RIVAL = "rival"
    NEUTRAL = "neutral"
    MINOR = "minor"
    OTHER = "other"

    @classmethod
    def from_string(cls, value: str) -> "CharacterRole":
        """Convert a string to a CharacterRole enum."""
        value_lower = value.lower().replace(" ", "_").replace("-", "_")
        for role in cls:
            if role.value == value_lower:
                return role
        return cls.OTHER


@dataclass
class Character:
    """
    Represents a character in the novel.

    Attributes:
        name: Character's name
        role: Their role in the story (protagonist, antagonist, etc.)
        age: Character's age
        appearance: Physical description
        personality: Personality traits and characteristics
        backstory: Character's background and history
        motivations: What drives this character
        relationships: Relationships with other characters
        speech_pattern: How they talk (formal, casual, accent, etc.)
        quirks: Unique habits or mannerisms
        secrets: Hidden aspects of the character
        arc: Character development arc
        current_state: Current emotional/physical state in the story
        is_player_character: Whether this is the writer's character to play
    """
    name: str
    role: CharacterRole = CharacterRole.OTHER
    age: str = ""
    appearance: str = ""
    personality: str = ""
    backstory: str = ""
    motivations: str = ""
    relationships: str = ""
    speech_pattern: str = ""
    quirks: str = ""
    secrets: str = ""
    arc: str = ""
    current_state: str = ""
    is_player_character: bool = False

    def get_context(self, include_secrets: bool = True) -> str:
        """
        Generate a context string describing the character.

        Args:
            include_secrets: Whether to include character secrets (for AI roleplay)
        """
        role_display = self.role.value.replace("_", " ").title()
        context_parts = [
            f"### {self.name}",
            f"**Role:** {role_display}",
        ]

        if self.is_player_character:
            context_parts.append("**[Player Character]**")

        if self.age:
            context_parts.append(f"**Age:** {self.age}")
        if self.appearance:
            context_parts.append(f"\n**Appearance:** {self.appearance}")
        if self.personality:
            context_parts.append(f"\n**Personality:** {self.personality}")
        if self.backstory:
            context_parts.append(f"\n**Backstory:** {self.backstory}")
        if self.motivations:
            context_parts.append(f"\n**Motivations:** {self.motivations}")
        if self.relationships:
            context_parts.append(f"\n**Relationships:** {self.relationships}")
        if self.speech_pattern:
            context_parts.append(f"\n**Speech Pattern:** {self.speech_pattern}")
        if self.quirks:
            context_parts.append(f"\n**Quirks:** {self.quirks}")
        if include_secrets and self.secrets:
            context_parts.append(f"\n**Secrets:** {self.secrets}")
        if self.arc:
            context_parts.append(f"\n**Character Arc:** {self.arc}")
        if self.current_state:
            context_parts.append(f"\n**Current State:** {self.current_state}")

        return "\n".join(context_parts)

    def get_roleplay_prompt(self) -> str:
        """Generate a prompt for how to roleplay this character."""
        prompt_parts = [f"When playing {self.name}:"]

        if self.personality:
            prompt_parts.append(f"- Embody these traits: {self.personality}")
        if self.speech_pattern:
            prompt_parts.append(f"- Speak in this manner: {self.speech_pattern}")
        if self.motivations:
            prompt_parts.append(f"- Be driven by: {self.motivations}")
        if self.quirks:
            prompt_parts.append(f"- Display these quirks: {self.quirks}")
        if self.current_state:
            prompt_parts.append(f"- Current emotional/physical state: {self.current_state}")

        return "\n".join(prompt_parts)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "role": self.role.value,
            "age": self.age,
            "appearance": self.appearance,
            "personality": self.personality,
            "backstory": self.backstory,
            "motivations": self.motivations,
            "relationships": self.relationships,
            "speech_pattern": self.speech_pattern,
            "quirks": self.quirks,
            "secrets": self.secrets,
            "arc": self.arc,
            "current_state": self.current_state,
            "is_player_character": self.is_player_character,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Character":
        """Create a Character from a dictionary."""
        role_value = data.pop("role", "other")
        return cls(
            role=CharacterRole.from_string(role_value),
            **data
        )


class CharacterManager:
    """
    Manages the collection of characters in a novel.
    """

    def __init__(self):
        self._characters: dict[str, Character] = {}

    def add_character(self, character: Character) -> None:
        """Add a character to the manager."""
        self._characters[character.name.lower()] = character

    def get_character(self, name: str) -> Optional[Character]:
        """Get a character by name (case-insensitive)."""
        return self._characters.get(name.lower())

    def remove_character(self, name: str) -> bool:
        """Remove a character by name. Returns True if removed."""
        key = name.lower()
        if key in self._characters:
            del self._characters[key]
            return True
        return False

    def get_all_characters(self) -> list[Character]:
        """Get all characters."""
        return list(self._characters.values())

    def get_player_characters(self) -> list[Character]:
        """Get all player characters."""
        return [c for c in self._characters.values() if c.is_player_character]

    def get_npc_characters(self) -> list[Character]:
        """Get all non-player characters (for AI to roleplay)."""
        return [c for c in self._characters.values() if not c.is_player_character]

    def get_characters_by_role(self, role: CharacterRole) -> list[Character]:
        """Get all characters with a specific role."""
        return [c for c in self._characters.values() if c.role == role]

    def get_context(self, include_player_chars: bool = True) -> str:
        """Generate context for all characters."""
        context_parts = ["## Characters\n"]

        # Group by player vs NPC
        player_chars = self.get_player_characters()
        npc_chars = self.get_npc_characters()

        if include_player_chars and player_chars:
            context_parts.append("### Player Characters (Writer's characters)\n")
            for char in player_chars:
                context_parts.append(char.get_context())
                context_parts.append("\n---\n")

        if npc_chars:
            context_parts.append("### Non-Player Characters (AI will roleplay these)\n")
            for char in npc_chars:
                context_parts.append(char.get_context())
                context_parts.append("\n---\n")

        return "\n".join(context_parts)

    def get_npc_roleplay_prompts(self) -> str:
        """Generate roleplay prompts for all NPCs."""
        prompts = ["## Character Roleplay Guidelines\n"]
        for char in self.get_npc_characters():
            prompts.append(char.get_roleplay_prompt())
            prompts.append("")
        return "\n".join(prompts)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "characters": [c.to_dict() for c in self._characters.values()]
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CharacterManager":
        """Create a CharacterManager from a dictionary."""
        manager = cls()
        for char_data in data.get("characters", []):
            manager.add_character(Character.from_dict(char_data))
        return manager

    def __len__(self) -> int:
        return len(self._characters)

    def __iter__(self):
        return iter(self._characters.values())
