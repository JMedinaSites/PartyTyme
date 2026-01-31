"""
Roleplay Engine module.

Handles the core roleplay logic, generating contextual responses based on
the novel's world, characters, and story.
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

from .novel import Novel
from .character import Character, CharacterManager


@dataclass
class RoleplayMessage:
    """Represents a message in the roleplay session."""
    role: str  # "player", "narrator", "character:{name}"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    character_name: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "character_name": self.character_name,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "RoleplayMessage":
        """Create from dictionary."""
        timestamp = data.get("timestamp")
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        return cls(
            role=data["role"],
            content=data["content"],
            timestamp=timestamp or datetime.now(),
            character_name=data.get("character_name"),
        )

    def format_display(self) -> str:
        """Format message for display."""
        if self.role == "player":
            char_name = self.character_name or "You"
            return f"\n[{char_name}]\n{self.content}\n"
        elif self.role == "narrator":
            return f"\n[Narrator]\n{self.content}\n"
        elif self.role.startswith("character:"):
            char_name = self.character_name or self.role.split(":", 1)[1]
            return f"\n[{char_name}]\n{self.content}\n"
        return f"\n{self.content}\n"


class RoleplayEngine:
    """
    Core engine for handling novel roleplay sessions.

    This engine manages the context, generates prompts, and maintains
    the narrative flow of the roleplay session.
    """

    def __init__(
        self,
        novel: Novel,
        character_manager: CharacterManager,
    ):
        self.novel = novel
        self.character_manager = character_manager
        self.history: list[RoleplayMessage] = []
        self.scene_description: str = ""
        self.current_location: str = ""

    def set_scene(self, description: str, location: str = "") -> None:
        """Set the current scene for the roleplay."""
        self.scene_description = description
        self.current_location = location

    def add_player_action(
        self,
        content: str,
        character_name: Optional[str] = None
    ) -> RoleplayMessage:
        """Add a player action/dialogue to the history."""
        # If no character specified, use the first player character
        if not character_name:
            player_chars = self.character_manager.get_player_characters()
            if player_chars:
                character_name = player_chars[0].name

        message = RoleplayMessage(
            role="player",
            content=content,
            character_name=character_name,
        )
        self.history.append(message)
        return message

    def add_narrator_response(self, content: str) -> RoleplayMessage:
        """Add a narrator response to the history."""
        message = RoleplayMessage(
            role="narrator",
            content=content,
        )
        self.history.append(message)
        return message

    def add_character_response(
        self,
        character_name: str,
        content: str
    ) -> RoleplayMessage:
        """Add a character's response to the history."""
        message = RoleplayMessage(
            role=f"character:{character_name}",
            content=content,
            character_name=character_name,
        )
        self.history.append(message)
        return message

    def build_system_prompt(self) -> str:
        """Build the system prompt for AI roleplay."""
        prompt_parts = [
            "You are a creative writing assistant helping a novelist roleplay their story.",
            "You will take on the role of the world, narrator, and all non-player characters.",
            "",
            "# Your Responsibilities:",
            "1. **Narrator**: Describe the world, atmosphere, and events",
            "2. **NPCs**: Roleplay all non-player characters authentically",
            "3. **World**: React to player actions in ways consistent with the world rules",
            "4. **Story**: Help advance the plot while respecting the writer's vision",
            "",
            "# Guidelines:",
            "- Stay true to each character's personality, speech patterns, and motivations",
            "- Maintain consistency with the world's rules and atmosphere",
            "- Be descriptive but concise - match the novel's writing style",
            "- Never control the player's character(s) - only describe their surroundings and others' reactions",
            "- Leave room for the writer to respond and make choices",
            "- Use the specified POV and writing style",
            "- Create dramatic tension and interesting scenarios",
            "- Remember character relationships and ongoing plot threads",
            "",
        ]

        # Add novel context
        prompt_parts.append(self.novel.get_context())
        prompt_parts.append("")

        # Add character context
        prompt_parts.append(self.character_manager.get_context())
        prompt_parts.append("")

        # Add NPC roleplay guidelines
        prompt_parts.append(self.character_manager.get_npc_roleplay_prompts())

        return "\n".join(prompt_parts)

    def build_context_message(self) -> str:
        """Build the current context/scene message."""
        context_parts = []

        if self.current_location:
            context_parts.append(f"**Current Location:** {self.current_location}")

        if self.scene_description:
            context_parts.append(f"\n**Scene:** {self.scene_description}")

        if self.novel.current_plot_point:
            context_parts.append(f"\n**Plot Context:** {self.novel.current_plot_point}")

        return "\n".join(context_parts)

    def get_recent_history(self, max_messages: int = 20) -> list[RoleplayMessage]:
        """Get recent history for context."""
        return self.history[-max_messages:]

    def format_history_for_prompt(self, max_messages: int = 20) -> str:
        """Format recent history for inclusion in prompts."""
        recent = self.get_recent_history(max_messages)
        if not recent:
            return "[No previous actions in this scene]"

        formatted = ["## Recent Events:\n"]
        for msg in recent:
            formatted.append(msg.format_display())

        return "\n".join(formatted)

    def generate_response_prompt(self, player_input: str) -> str:
        """
        Generate a prompt for the AI to respond to player input.

        Returns the prompt that should be sent to an AI model.
        """
        prompt_parts = [
            self.build_context_message(),
            "",
            self.format_history_for_prompt(),
            "",
            "---",
            "",
            f"**Player Action/Dialogue:**",
            player_input,
            "",
            "---",
            "",
            "Respond as the narrator and/or relevant NPCs. Be descriptive and stay in character.",
            "Format character dialogue with the character's name, like:",
            "[Character Name]: \"Their dialogue here.\"",
            "",
            "Include narrative description between dialogue as needed.",
        ]

        return "\n".join(prompt_parts)

    def get_scene_starter_prompt(self) -> str:
        """Generate a prompt to start a new scene."""
        prompt_parts = [
            self.build_context_message(),
            "",
            "---",
            "",
            "Set the scene for the player. Describe the current situation,",
            "atmosphere, and any NPCs present. Give the player something to react to.",
            "End with a moment that invites player action.",
        ]

        return "\n".join(prompt_parts)

    def update_character_state(self, character_name: str, new_state: str) -> bool:
        """Update a character's current state."""
        char = self.character_manager.get_character(character_name)
        if char:
            char.current_state = new_state
            return True
        return False

    def update_plot_point(self, new_plot_point: str) -> None:
        """Update the current plot point."""
        self.novel.current_plot_point = new_plot_point

    def clear_history(self) -> None:
        """Clear the roleplay history."""
        self.history = []

    def to_dict(self) -> dict:
        """Convert engine state to dictionary for serialization."""
        return {
            "novel": self.novel.to_dict(),
            "character_manager": self.character_manager.to_dict(),
            "history": [msg.to_dict() for msg in self.history],
            "scene_description": self.scene_description,
            "current_location": self.current_location,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "RoleplayEngine":
        """Create an engine from a dictionary."""
        from .novel import Novel
        from .character import CharacterManager

        novel = Novel.from_dict(data["novel"])
        char_manager = CharacterManager.from_dict(data["character_manager"])

        engine = cls(novel, char_manager)
        engine.scene_description = data.get("scene_description", "")
        engine.current_location = data.get("current_location", "")
        engine.history = [
            RoleplayMessage.from_dict(msg)
            for msg in data.get("history", [])
        ]

        return engine
