"""
Command Line Interface for the Novel Roleplay Assistant.

Provides an interactive interface for writers to set up their novels
and engage in roleplay sessions.
"""

import os
import sys
from typing import Optional, Callable

from .novel import Novel, World, Genre
from .character import Character, CharacterRole, CharacterManager
from .engine import RoleplayEngine
from .session import Session, SessionManager


def clear_screen() -> None:
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(text: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def print_subheader(text: str) -> None:
    """Print a formatted subheader."""
    print("\n" + "-" * 40)
    print(f"  {text}")
    print("-" * 40 + "\n")


def get_input(prompt: str, required: bool = False, default: str = "") -> str:
    """Get user input with optional default value."""
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "

    while True:
        value = input(prompt).strip()
        if not value and default:
            return default
        if not value and required:
            print("This field is required. Please enter a value.")
            continue
        return value


def get_multiline_input(prompt: str) -> str:
    """Get multi-line input from user."""
    print(f"{prompt}")
    print("(Enter text, then press Enter twice to finish)")
    lines = []
    empty_count = 0

    while True:
        line = input()
        if line == "":
            empty_count += 1
            if empty_count >= 1:
                break
        else:
            empty_count = 0
            lines.append(line)

    return "\n".join(lines)


def get_choice(options: list[str], prompt: str = "Select an option") -> int:
    """Present numbered options and get user choice."""
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    print()

    while True:
        try:
            choice = int(get_input(prompt, required=True))
            if 1 <= choice <= len(options):
                return choice - 1
            print(f"Please enter a number between 1 and {len(options)}")
        except ValueError:
            print("Please enter a valid number")


def confirm(prompt: str, default: bool = False) -> bool:
    """Get yes/no confirmation from user."""
    default_str = "Y/n" if default else "y/N"
    response = get_input(f"{prompt} [{default_str}]").lower()

    if not response:
        return default
    return response in ("y", "yes", "true", "1")


class NovelRoleplayCLI:
    """
    Main CLI application for the Novel Roleplay Assistant.
    """

    def __init__(self):
        self.session_manager = SessionManager()
        self.current_session: Optional[Session] = None
        self.response_handler: Optional[Callable[[str], str]] = None

    def set_response_handler(self, handler: Callable[[str], str]) -> None:
        """
        Set the handler function for generating AI responses.

        The handler should take a prompt string and return a response string.
        This allows integration with any AI provider.
        """
        self.response_handler = handler

    def run(self) -> None:
        """Run the main CLI application."""
        clear_screen()
        print_header("Novel Roleplay Assistant")
        print("Welcome! This tool helps you roleplay your novel.")
        print("You'll take on your protagonist while I play the world and other characters.\n")

        self.main_menu()

    def main_menu(self) -> None:
        """Display and handle main menu."""
        while True:
            print_subheader("Main Menu")

            options = [
                "Create New Novel Session",
                "Load Existing Session",
                "Quick Start (Guided Setup)",
                "Help",
                "Exit",
            ]

            choice = get_choice(options)

            if choice == 0:
                self.create_novel_flow()
            elif choice == 1:
                self.load_session_menu()
            elif choice == 2:
                self.quick_start()
            elif choice == 3:
                self.show_help()
            elif choice == 4:
                print("\nThank you for using Novel Roleplay Assistant!")
                print("Happy writing!\n")
                sys.exit(0)

    def quick_start(self) -> None:
        """Guided quick start for new users."""
        clear_screen()
        print_header("Quick Start Guide")
        print("Let's set up your novel in just a few steps!\n")

        # Get novel basics
        title = get_input("What's the title of your novel?", required=True)

        print("\nWhat genre is your novel?")
        genres = [g.value.replace("_", " ").title() for g in Genre]
        genre_choice = get_choice(genres)
        genre = list(Genre)[genre_choice]

        # Get world basics
        print_subheader("World Building")
        world_name = get_input("What's your world/setting called?", default=title + " World")
        world_desc = get_input("Briefly describe your world (1-2 sentences)")
        time_period = get_input("When does the story take place?", default="Contemporary")

        world = World(
            name=world_name,
            description=world_desc,
            time_period=time_period,
        )

        novel = Novel(
            title=title,
            genre=genre,
            world=world,
        )

        # Get protagonist
        print_subheader("Your Main Character")
        print("Tell me about the character YOU will be playing.\n")

        char_manager = CharacterManager()

        protagonist = self.create_character_quick(is_player=True)
        char_manager.add_character(protagonist)

        # Optional: Add one NPC
        if confirm("\nWould you like to add another character for me to play?"):
            npc = self.create_character_quick(is_player=False)
            char_manager.add_character(npc)

        # Create session
        session_name = get_input("Name this session", default=f"{title} - Session 1")
        self.current_session = self.session_manager.create_session(
            name=session_name,
            novel=novel,
            character_manager=char_manager,
        )

        print("\n✓ Your novel is set up and ready!")
        self.session_menu()

    def create_character_quick(self, is_player: bool = False) -> Character:
        """Quick character creation with minimal fields."""
        role_type = "your" if is_player else "this"

        name = get_input(f"What's {role_type} character's name?", required=True)

        if not is_player:
            print("\nWhat role does this character play?")
            roles = [r.value.replace("_", " ").title() for r in CharacterRole]
            role_choice = get_choice(roles)
            role = list(CharacterRole)[role_choice]
        else:
            role = CharacterRole.PROTAGONIST

        personality = get_input("Describe their personality briefly")
        appearance = get_input("Describe their appearance briefly")

        return Character(
            name=name,
            role=role,
            personality=personality,
            appearance=appearance,
            is_player_character=is_player,
        )

    def create_novel_flow(self) -> None:
        """Full novel creation flow."""
        clear_screen()
        print_header("Create New Novel")

        # Novel details
        title = get_input("Novel Title", required=True)

        print("\nSelect Genre:")
        genres = [g.value.replace("_", " ").title() for g in Genre]
        genre_choice = get_choice(genres)
        genre = list(Genre)[genre_choice]

        synopsis = get_multiline_input("\nNovel Synopsis (optional):")
        themes = get_input("Major Themes (comma-separated)")
        pov = get_input("Point of View", default="third person limited")
        writing_style = get_input("Writing Style (e.g., 'lyrical', 'sparse', 'humorous')")

        # World building
        print_subheader("World Building")

        world_name = get_input("World/Setting Name", required=True)
        world_desc = get_multiline_input("World Description:")
        time_period = get_input("Time Period")
        geography = get_multiline_input("Geography & Key Locations:")
        magic_system = get_multiline_input("Magic/Technology System (if applicable):")
        culture = get_multiline_input("Culture & Society:")
        history = get_multiline_input("Relevant History:")
        rules = get_multiline_input("World Rules (what's possible/impossible):")
        atmosphere = get_input("Overall Atmosphere/Tone")

        world = World(
            name=world_name,
            description=world_desc,
            time_period=time_period,
            geography=geography,
            magic_system=magic_system,
            culture=culture,
            history=history,
            rules=rules,
            atmosphere=atmosphere,
        )

        novel = Novel(
            title=title,
            genre=genre,
            world=world,
            synopsis=synopsis,
            themes=themes,
            pov=pov,
            writing_style=writing_style,
        )

        # Characters
        print_subheader("Character Creation")
        char_manager = CharacterManager()

        print("Let's add your characters. Start with your protagonist (the character you'll play).\n")

        while True:
            is_first = len(char_manager) == 0
            char = self.create_character_full(
                is_player=is_first,
                is_first=is_first
            )
            char_manager.add_character(char)

            print(f"\n✓ Added {char.name}")

            if not confirm("Add another character?"):
                break

        # Create session
        session_name = get_input("\nSession Name", default=f"{title} - Session 1")
        description = get_input("Session Description (optional)")

        self.current_session = self.session_manager.create_session(
            name=session_name,
            novel=novel,
            character_manager=char_manager,
            description=description,
        )

        print("\n✓ Novel and session created successfully!")
        self.session_menu()

    def create_character_full(self, is_player: bool = False, is_first: bool = False) -> Character:
        """Full character creation with all fields."""
        if is_first:
            print("This will be YOUR character to play.\n")

        name = get_input("Character Name", required=True)

        if not is_player:
            print("\nCharacter Role:")
            roles = [r.value.replace("_", " ").title() for r in CharacterRole]
            role_choice = get_choice(roles)
            role = list(CharacterRole)[role_choice]
        else:
            role = CharacterRole.PROTAGONIST

        age = get_input("Age")
        appearance = get_multiline_input("Appearance:")
        personality = get_multiline_input("Personality:")
        backstory = get_multiline_input("Backstory:")
        motivations = get_multiline_input("Motivations/Goals:")
        relationships = get_multiline_input("Relationships with other characters:")
        speech_pattern = get_input("Speech Pattern (formal, casual, accent, etc.)")
        quirks = get_input("Quirks/Mannerisms")
        secrets = get_multiline_input("Secrets (only you and I will know):")
        arc = get_multiline_input("Character Arc (how they'll change):")
        current_state = get_input("Current State (at story start)")

        return Character(
            name=name,
            role=role,
            age=age,
            appearance=appearance,
            personality=personality,
            backstory=backstory,
            motivations=motivations,
            relationships=relationships,
            speech_pattern=speech_pattern,
            quirks=quirks,
            secrets=secrets,
            arc=arc,
            current_state=current_state,
            is_player_character=is_player,
        )

    def load_session_menu(self) -> None:
        """Display and load existing sessions."""
        sessions = self.session_manager.list_sessions()

        if not sessions:
            print("\nNo saved sessions found.")
            print("Create a new session to get started.\n")
            return

        print_subheader("Load Session")

        options = [
            f"{s['name']} ({s['novel_title']}) - {s['updated_at'][:10]}"
            for s in sessions
        ]
        options.append("Back to Main Menu")

        choice = get_choice(options)

        if choice == len(options) - 1:
            return

        session_id = sessions[choice]["id"]
        self.current_session = self.session_manager.load_session(session_id)

        if self.current_session:
            print(f"\n✓ Loaded session: {self.current_session.name}")
            self.session_menu()
        else:
            print("\nError loading session.")

    def session_menu(self) -> None:
        """Menu for an active session."""
        while True:
            print_subheader(f"Session: {self.current_session.name}")
            print(f"Novel: {self.current_session.novel_title}")
            print(f"History: {len(self.current_session.engine.history)} messages\n")

            options = [
                "Start/Continue Roleplay",
                "Set Scene",
                "View Characters",
                "Edit Characters",
                "Add Character",
                "Update Plot Point",
                "View Full Context",
                "Export Transcript",
                "Save Session",
                "Back to Main Menu",
            ]

            choice = get_choice(options)

            if choice == 0:
                self.roleplay_loop()
            elif choice == 1:
                self.set_scene()
            elif choice == 2:
                self.view_characters()
            elif choice == 3:
                self.edit_character_menu()
            elif choice == 4:
                self.add_character()
            elif choice == 5:
                self.update_plot_point()
            elif choice == 6:
                self.view_context()
            elif choice == 7:
                self.export_transcript()
            elif choice == 8:
                self.save_current_session()
            elif choice == 9:
                self.save_current_session()
                self.current_session = None
                return

    def set_scene(self) -> None:
        """Set the current scene for roleplay."""
        print_subheader("Set Scene")

        location = get_input("Current Location")
        description = get_multiline_input("Scene Description:")

        self.current_session.engine.set_scene(description, location)
        self.save_current_session()
        print("\n✓ Scene set!")

    def view_characters(self) -> None:
        """View all characters."""
        print_subheader("Characters")
        print(self.current_session.engine.character_manager.get_context())
        input("\nPress Enter to continue...")

    def edit_character_menu(self) -> None:
        """Edit existing characters."""
        chars = self.current_session.engine.character_manager.get_all_characters()

        if not chars:
            print("\nNo characters to edit.")
            return

        print_subheader("Edit Character")

        options = [c.name for c in chars]
        options.append("Back")

        choice = get_choice(options)

        if choice == len(options) - 1:
            return

        char = chars[choice]
        self.edit_character(char)

    def edit_character(self, char: Character) -> None:
        """Edit a specific character."""
        print(f"\nEditing: {char.name}")
        print("Press Enter to keep current value\n")

        char.personality = get_input("Personality", default=char.personality)
        char.current_state = get_input("Current State", default=char.current_state)
        char.motivations = get_input("Motivations", default=char.motivations)

        if confirm("Edit more details?"):
            char.appearance = get_input("Appearance", default=char.appearance)
            char.speech_pattern = get_input("Speech Pattern", default=char.speech_pattern)
            char.relationships = get_input("Relationships", default=char.relationships)

        self.save_current_session()
        print("\n✓ Character updated!")

    def add_character(self) -> None:
        """Add a new character."""
        print_subheader("Add New Character")

        if confirm("Use quick character creation?", default=True):
            is_player = confirm("Is this YOUR character to play?")
            char = self.create_character_quick(is_player=is_player)
        else:
            is_player = confirm("Is this YOUR character to play?")
            char = self.create_character_full(is_player=is_player)

        self.current_session.engine.character_manager.add_character(char)
        self.save_current_session()
        print(f"\n✓ Added {char.name}!")

    def update_plot_point(self) -> None:
        """Update the current plot point."""
        print_subheader("Update Plot Point")

        current = self.current_session.engine.novel.current_plot_point
        if current:
            print(f"Current: {current}\n")

        new_plot = get_multiline_input("New Plot Point:")
        self.current_session.engine.update_plot_point(new_plot)
        self.save_current_session()
        print("\n✓ Plot point updated!")

    def view_context(self) -> None:
        """View the full novel context."""
        print_subheader("Full Novel Context")
        print(self.current_session.engine.build_system_prompt())
        input("\nPress Enter to continue...")

    def export_transcript(self) -> None:
        """Export the roleplay transcript."""
        from pathlib import Path

        filename = get_input(
            "Export filename",
            default=f"{self.current_session.id}_transcript.md"
        )

        export_path = Path.cwd() / filename

        if self.session_manager.export_transcript(
            self.current_session.id,
            export_path
        ):
            print(f"\n✓ Transcript exported to: {export_path}")
        else:
            print("\nError exporting transcript.")

    def save_current_session(self) -> None:
        """Save the current session."""
        if self.current_session:
            self.session_manager.save_session(self.current_session)
            print("✓ Session saved")

    def roleplay_loop(self) -> None:
        """Main roleplay interaction loop."""
        clear_screen()
        print_header(f"Roleplay: {self.current_session.novel_title}")

        engine = self.current_session.engine

        # Show current context
        if engine.current_location or engine.scene_description:
            print(engine.build_context_message())
            print()

        # Show recent history
        recent = engine.get_recent_history(5)
        if recent:
            print("-" * 40)
            print("Recent events:")
            for msg in recent:
                print(msg.format_display())
            print("-" * 40)

        print("\nCommands: /scene, /chars, /save, /plot, /clear, /help, /back")
        print("Or just type your action/dialogue to continue the story.\n")

        while True:
            player_input = input("\n> ").strip()

            if not player_input:
                continue

            # Handle commands
            if player_input.startswith("/"):
                if self.handle_roleplay_command(player_input):
                    continue
                else:
                    break

            # Add player action
            engine.add_player_action(player_input)

            # Generate response
            if self.response_handler:
                prompt = engine.generate_response_prompt(player_input)
                response = self.response_handler(prompt)
                engine.add_narrator_response(response)
                print(f"\n{response}")
            else:
                # No AI handler - show prompt instead
                prompt = engine.generate_response_prompt(player_input)
                print("\n[AI Response Prompt Generated]")
                print("-" * 40)
                print(prompt)
                print("-" * 40)
                print("\n(Set a response handler to get AI responses)")

                # Allow manual response entry
                if confirm("Enter a response manually?"):
                    response = get_multiline_input("Response:")
                    engine.add_narrator_response(response)

            # Auto-save periodically
            if len(engine.history) % 5 == 0:
                self.save_current_session()

    def handle_roleplay_command(self, command: str) -> bool:
        """
        Handle roleplay slash commands.

        Returns True to continue roleplay, False to exit.
        """
        cmd = command.lower().split()[0]

        if cmd == "/back":
            self.save_current_session()
            return False

        elif cmd == "/save":
            self.save_current_session()
            print("✓ Session saved")

        elif cmd == "/scene":
            self.set_scene()

        elif cmd == "/chars":
            self.view_characters()

        elif cmd == "/plot":
            self.update_plot_point()

        elif cmd == "/clear":
            if confirm("Clear roleplay history?"):
                self.current_session.engine.clear_history()
                print("✓ History cleared")

        elif cmd == "/help":
            print("\nRoleplay Commands:")
            print("  /scene  - Set or change the current scene")
            print("  /chars  - View all characters")
            print("  /plot   - Update the current plot point")
            print("  /save   - Save the session")
            print("  /clear  - Clear roleplay history")
            print("  /back   - Return to session menu")
            print("\nJust type normally to roleplay!")

        else:
            print(f"Unknown command: {cmd}")
            print("Type /help for available commands")

        return True

    def show_help(self) -> None:
        """Show help information."""
        clear_screen()
        print_header("Help - Novel Roleplay Assistant")

        print("""
This tool helps novelists roleplay their stories to:
- Explore character interactions
- Test dialogue and scenes
- Develop plot points
- Stay in character while writing

HOW IT WORKS:
1. Create a novel with world-building details
2. Add characters - mark one as YOUR character
3. The system plays all other characters and the world
4. You write actions/dialogue for your character
5. The system responds as the narrator and NPCs

TIPS:
- Be detailed in character descriptions for better roleplay
- Update the "current plot point" to guide the narrative
- Set scenes before starting roleplay
- Export transcripts to use in your actual novel

COMMANDS IN ROLEPLAY:
- Type your action or dialogue normally
- Use /scene to change settings
- Use /chars to review characters
- Use /save to save progress
- Use /back to return to menu

SESSIONS:
- Sessions auto-save your progress
- Load previous sessions to continue
- Export transcripts for reference
        """)

        input("\nPress Enter to continue...")


def main():
    """Main entry point."""
    cli = NovelRoleplayCLI()
    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nGoodbye! Your session has been saved.")
        if cli.current_session:
            cli.save_current_session()
        sys.exit(0)


if __name__ == "__main__":
    main()
