"""
Novel and World configuration module.

Defines the Novel and World classes for storing novel metadata and world-building details.
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class Genre(Enum):
    """Common novel genres."""
    FANTASY = "fantasy"
    SCIENCE_FICTION = "science_fiction"
    ROMANCE = "romance"
    MYSTERY = "mystery"
    THRILLER = "thriller"
    HORROR = "horror"
    HISTORICAL = "historical"
    CONTEMPORARY = "contemporary"
    LITERARY = "literary"
    YOUNG_ADULT = "young_adult"
    ADVENTURE = "adventure"
    DYSTOPIAN = "dystopian"
    PARANORMAL = "paranormal"
    WESTERN = "western"
    OTHER = "other"

    @classmethod
    def from_string(cls, value: str) -> "Genre":
        """Convert a string to a Genre enum."""
        value_lower = value.lower().replace(" ", "_").replace("-", "_")
        for genre in cls:
            if genre.value == value_lower:
                return genre
        return cls.OTHER


@dataclass
class World:
    """
    Represents the world/setting of a novel.

    Attributes:
        name: The name of the world or setting
        description: Detailed description of the world
        time_period: When the story takes place (e.g., "Medieval", "2150 AD", "Victorian Era")
        geography: Description of key locations and geography
        magic_system: Description of magic/technology systems if applicable
        culture: Cultural aspects of the world
        history: Relevant historical background
        rules: Special rules or laws that govern this world
        atmosphere: The general mood/tone of the world
    """
    name: str
    description: str = ""
    time_period: str = ""
    geography: str = ""
    magic_system: str = ""
    culture: str = ""
    history: str = ""
    rules: str = ""
    atmosphere: str = ""

    def get_context(self) -> str:
        """Generate a context string describing the world for roleplay."""
        context_parts = [f"## World: {self.name}"]

        if self.description:
            context_parts.append(f"\n### Description\n{self.description}")
        if self.time_period:
            context_parts.append(f"\n### Time Period\n{self.time_period}")
        if self.geography:
            context_parts.append(f"\n### Geography & Locations\n{self.geography}")
        if self.magic_system:
            context_parts.append(f"\n### Magic/Technology System\n{self.magic_system}")
        if self.culture:
            context_parts.append(f"\n### Culture & Society\n{self.culture}")
        if self.history:
            context_parts.append(f"\n### History\n{self.history}")
        if self.rules:
            context_parts.append(f"\n### World Rules\n{self.rules}")
        if self.atmosphere:
            context_parts.append(f"\n### Atmosphere & Tone\n{self.atmosphere}")

        return "\n".join(context_parts)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "description": self.description,
            "time_period": self.time_period,
            "geography": self.geography,
            "magic_system": self.magic_system,
            "culture": self.culture,
            "history": self.history,
            "rules": self.rules,
            "atmosphere": self.atmosphere,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "World":
        """Create a World from a dictionary."""
        return cls(**data)


@dataclass
class Novel:
    """
    Represents a novel with its metadata and world.

    Attributes:
        title: The title of the novel
        genre: The genre(s) of the novel
        world: The World object containing setting details
        synopsis: Brief synopsis of the story
        themes: Major themes explored in the novel
        current_plot_point: Where the story currently is (for roleplay context)
        writing_style: The desired writing/narrative style
        pov: Point of view (first person, third person, etc.)
        notes: Additional notes for the roleplay
    """
    title: str
    genre: Genre = Genre.OTHER
    world: Optional[World] = None
    synopsis: str = ""
    themes: str = ""
    current_plot_point: str = ""
    writing_style: str = ""
    pov: str = "third person limited"
    notes: str = ""

    def get_context(self) -> str:
        """Generate a complete context string for the novel."""
        context_parts = [
            f"# Novel: {self.title}",
            f"\n**Genre:** {self.genre.value.replace('_', ' ').title()}",
            f"**POV:** {self.pov}",
        ]

        if self.synopsis:
            context_parts.append(f"\n### Synopsis\n{self.synopsis}")
        if self.themes:
            context_parts.append(f"\n### Themes\n{self.themes}")
        if self.writing_style:
            context_parts.append(f"\n### Writing Style\n{self.writing_style}")
        if self.current_plot_point:
            context_parts.append(f"\n### Current Plot Point\n{self.current_plot_point}")
        if self.notes:
            context_parts.append(f"\n### Additional Notes\n{self.notes}")

        if self.world:
            context_parts.append(f"\n{self.world.get_context()}")

        return "\n".join(context_parts)

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "title": self.title,
            "genre": self.genre.value,
            "world": self.world.to_dict() if self.world else None,
            "synopsis": self.synopsis,
            "themes": self.themes,
            "current_plot_point": self.current_plot_point,
            "writing_style": self.writing_style,
            "pov": self.pov,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Novel":
        """Create a Novel from a dictionary."""
        world_data = data.pop("world", None)
        genre_value = data.pop("genre", "other")

        return cls(
            genre=Genre.from_string(genre_value),
            world=World.from_dict(world_data) if world_data else None,
            **data
        )
