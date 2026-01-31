# Novel Roleplay Assistant

A powerful tool for writers to roleplay their novels. Define your world, create characters, and engage in interactive storytelling where you play your protagonist while the system takes on the role of the world, narrator, and all other characters.

## Features

- **World Building**: Define your novel's setting with detailed world-building options including geography, magic systems, culture, and more
- **Character Management**: Create rich, detailed characters with personalities, backstories, motivations, and secrets
- **Interactive Roleplay**: Play as your protagonist while the system roleplays all NPCs authentically
- **Session Management**: Save, load, and continue roleplay sessions
- **Export Transcripts**: Export your roleplay sessions as readable transcripts for reference
- **AI-Ready**: Designed to integrate with any AI provider for generating responses

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd PartyTyme

# No dependencies required! Uses Python standard library only.
# Python 3.10+ recommended

# Run the demo
python main.py --demo

# Start the interactive CLI
python main.py
```

## Quick Start

1. **Run the program**:
   ```bash
   python main.py
   ```

2. **Choose "Quick Start"** from the main menu for a guided setup

3. **Enter your novel details**:
   - Title and genre
   - World/setting name and description
   - Your main character (protagonist)
   - Optional: Additional characters

4. **Start roleplaying!**

## Usage

### Main Menu Options

- **Create New Novel Session**: Full setup wizard for detailed novel configuration
- **Load Existing Session**: Continue a previous roleplay session
- **Quick Start**: Simplified setup for getting started fast
- **Help**: View usage instructions

### During Roleplay

Type your character's actions and dialogue naturally:

```
> *Kira scans the crowded hall, noting the exits* "I'm looking for Master Theron."

> "What do you mean the library is off-limits?"

> *She crosses her arms and waits*
```

### Roleplay Commands

| Command | Description |
|---------|-------------|
| `/scene` | Set or change the current scene |
| `/chars` | View all characters |
| `/plot` | Update the current plot point |
| `/save` | Save the session |
| `/clear` | Clear roleplay history |
| `/back` | Return to session menu |
| `/help` | Show available commands |

## Project Structure

```
novel_roleplay/
├── __init__.py      # Package initialization
├── novel.py         # Novel and World classes
├── character.py     # Character and CharacterManager classes
├── engine.py        # RoleplayEngine - core roleplay logic
├── session.py       # Session management (save/load)
└── cli.py           # Command-line interface

main.py              # Entry point
requirements.txt     # Dependencies (none required)
README.md           # This file
```

## Integrating with AI

The system is designed to work with any AI provider. To integrate:

```python
from novel_roleplay.cli import NovelRoleplayCLI

def my_ai_handler(prompt: str) -> str:
    # Send prompt to your AI provider
    # Return the generated response
    response = my_ai_api.generate(prompt)
    return response

cli = NovelRoleplayCLI()
cli.set_response_handler(my_ai_handler)
cli.run()
```

### Example: Anthropic Claude Integration

```python
import anthropic
from novel_roleplay.cli import NovelRoleplayCLI
from novel_roleplay.engine import RoleplayEngine

client = anthropic.Anthropic()

def claude_handler(engine: RoleplayEngine):
    def handler(prompt: str) -> str:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=engine.build_system_prompt(),
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    return handler

cli = NovelRoleplayCLI()
# Set handler after session is created
# cli.set_response_handler(claude_handler(cli.current_session.engine))
cli.run()
```

## Character Roles

- **Protagonist**: Your main character (player-controlled)
- **Antagonist**: The main opposition
- **Deuteragonist**: Secondary main character
- **Love Interest**: Romantic interest
- **Mentor**: Teacher/guide figure
- **Sidekick**: Loyal companion
- **Ally**: Helpful character
- **Rival**: Competitive relationship
- **Neutral**: Neither friend nor foe
- **Minor**: Background character

## World Building Options

When creating your world, you can define:

- **Name**: What the world/setting is called
- **Description**: Overview of the world
- **Time Period**: When the story takes place
- **Geography**: Locations and terrain
- **Magic/Technology System**: How magic or tech works
- **Culture**: Society and customs
- **History**: Relevant backstory
- **Rules**: What's possible and impossible
- **Atmosphere**: The overall mood and tone

## Tips for Best Results

1. **Be detailed in character descriptions**: The more personality details you provide, the more authentic the roleplay
2. **Set clear scenes**: Use `/scene` to establish where and when events happen
3. **Update plot points**: Keep the current plot point updated to guide the narrative
4. **Use character secrets**: NPCs can have secrets that affect their behavior
5. **Export regularly**: Export transcripts to preserve your best scenes

## Session Storage

Sessions are saved to `~/.novel_roleplay/sessions/` as JSON files. You can:

- Export sessions to share or backup
- Import sessions from other users
- Export transcripts as readable Markdown

## Example: Fantasy Novel Setup

```
Novel: The Leyline Heir
Genre: Fantasy
World: The Shattered Realms
   - Floating islands connected by magical bridges
   - Magic comes from Leylines with dangerous costs
   - Society divided between Grounders and Highborn

Characters:
   - Kira (Protagonist, Player): Orphan from the lower islands
   - Theron (Mentor, NPC): Haunted scholar who knows her secret
   - Elena (Rival, NPC): Ambitious noble who becomes unlikely ally

Current Scene: Crystal Spire Academy entrance hall
```

Run `python main.py --demo` to see this example in action!

## License

MIT License - Feel free to use, modify, and distribute.

## Contributing

Contributions welcome! Areas for improvement:

- Rich terminal formatting
- Web interface
- AI provider integrations
- Collaborative roleplay support
- Plot tracking and story beats
- Character relationship mapping

---

Happy writing! May your characters surprise you.
