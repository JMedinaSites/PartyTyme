#!/usr/bin/env python3
"""
Novel Roleplay Assistant - Main Entry Point

A tool for writers to roleplay their novels, exploring character interactions
and plot development through interactive storytelling.

Usage:
    python main.py              - Start the interactive CLI
    python main.py --demo       - Run a demo session
    python main.py --help       - Show help
"""

import sys
import argparse
from novel_roleplay.cli import NovelRoleplayCLI, print_header
from novel_roleplay.novel import Novel, World, Genre
from novel_roleplay.character import Character, CharacterRole, CharacterManager


def create_demo_session():
    """Create a demo session to showcase the tool."""
    print_header("Demo: Fantasy Novel Setup")

    # Create a demo novel
    world = World(
        name="The Shattered Realms",
        description="A world fractured by an ancient cataclysm, where floating islands drift through magical storms and old grudges simmer between the surviving kingdoms.",
        time_period="Medieval fantasy with some magical technology",
        geography="Multiple floating islands connected by magical bridges and airships. The capital island of Aethoria houses the Crystal Spire.",
        magic_system="Magic flows from Leylines that connect the islands. Mages can tap into these lines, but overuse causes the Blight - a corruption of both land and soul.",
        culture="Society is divided between the Grounders (those who live on lower islands) and the Highborn (nobility on upper islands). Magic users are both revered and feared.",
        history="Two centuries ago, the Great Sundering shattered the continent. The Mage-Kings were blamed and hunted. Now magic is returning, and old prophecies stir.",
        rules="Magic always has a cost. The dead cannot be brought back. Promises made on Leylines are unbreakable. Iron disrupts magic.",
        atmosphere="Epic fantasy with political intrigue, found family themes, and questions about power and responsibility.",
    )

    novel = Novel(
        title="The Leyline Heir",
        genre=Genre.FANTASY,
        world=world,
        synopsis="When Kira discovers she's the last descendant of the Mage-Kings, she must choose between hiding from those who'd use her power and embracing a destiny that could heal—or destroy—the Shattered Realms.",
        themes="Found family, the burden of power, healing vs. destruction, class divide",
        pov="third person limited",
        writing_style="Vivid and immersive with moments of dry humor. Action scenes are kinetic; emotional scenes are introspective.",
        current_plot_point="Kira has just arrived at the Crystal Spire academy, hiding her true identity. She's about to meet her assigned mentor.",
    )

    # Create characters
    char_manager = CharacterManager()

    # Protagonist (player character)
    kira = Character(
        name="Kira",
        role=CharacterRole.PROTAGONIST,
        age="19",
        appearance="Lean and wiry with calloused hands from years of manual work. Dark curly hair often escaping its braid. Storm-gray eyes that sometimes flicker with silver light when she's emotional. Wears practical Grounder clothes that mark her as an outsider.",
        personality="Stubborn and fiercely independent, with a sharp tongue that hides deep insecurity. Protective of the vulnerable. Struggles to accept help but gives it freely. Quick to anger, slow to trust.",
        backstory="Raised in the lower islands as an orphan, working the docks since childhood. Never knew her parents. Discovered her powers accidentally when she saved a child from falling—and was seen by a Spire scout.",
        motivations="Survive the academy without being discovered. Find out the truth about her parents. Protect the other Grounders at the school.",
        relationships="Distrustful of Highborn. Loyal to her found family back home. Developing complicated feelings about her new world.",
        speech_pattern="Direct, sometimes blunt. Uses Grounder slang. Drops formality when stressed or angry. Rarely asks for things—demands or goes without.",
        quirks="Traces patterns on surfaces when thinking. Can't sit still during lectures. Hoards food in her room from old habit.",
        secrets="She's the last Mage-King heir. Her powers are far stronger than she lets on. She's terrified of becoming what the old Mage-Kings became.",
        arc="From isolated survivor to leader who learns to trust and accept her power responsibly.",
        current_state="Nervous, defensive, trying to observe everything without being noticed.",
        is_player_character=True,
    )

    # Mentor (NPC)
    theron = Character(
        name="Theron Ashford",
        role=CharacterRole.MENTOR,
        age="45",
        appearance="Tall and weathered with silver-streaked dark hair and a neat beard. Missing two fingers on his left hand. Dresses simply for a Highborn. Walks with a slight limp from an old injury. Kind eyes with deep shadows beneath them.",
        personality="Patient and observant. Speaks carefully but with hidden warmth. Haunted by past mistakes. Sees potential in unlikely places. Protective without being controlling.",
        backstory="Was once the realm's greatest Leyline scholar until an experiment went wrong, killing his apprentice and scarring him. Retreated from public life. Took the mentor position as penance.",
        motivations="Redemption for his past. Protecting students from making his mistakes. Secretly investigating the return of old magic.",
        relationships="Estranged from his noble family. Has few friends but deep loyalty to them. Knew Kira's parents—but she doesn't know this.",
        speech_pattern="Formal but not cold. Asks questions instead of giving orders. Quotes old texts when making points. Voice drops when discussing the past.",
        quirks="Rubs his scarred hand when thinking. Always carries a worn journal. Makes tea when having difficult conversations.",
        secrets="He knows exactly who Kira is. He's part of a secret society protecting Mage-King descendants. His accident wasn't entirely an accident.",
        arc="From guilt-ridden recluse to mentor who faces his past to protect the future.",
        current_state="Curious about his new student but maintaining professional distance. Worried about what her presence means.",
        is_player_character=False,
    )

    # Rival/Friend (NPC)
    elena = Character(
        name="Elena Voss",
        role=CharacterRole.RIVAL,
        age="18",
        appearance="Elegant and polished with golden hair always perfectly arranged. Sharp green eyes. Expensive clothes that she wears like armor. Beautiful in a cold, precise way.",
        personality="Ambitious and competitive. Masks insecurity with arrogance. Curious despite herself. Capable of kindness when no one's watching. Desperately wants to prove herself.",
        backstory="Youngest daughter of a powerful Highborn family. Expected to excel. Parents are disappointed she's 'only' a moderate talent. Feels constant pressure to be perfect.",
        motivations="Prove she's worthy of her family name. Be the best in her class. Secretly: find people who see her, not her family.",
        relationships="Complicated relationship with family. No real friends, only allies. Will become Kira's reluctant friend/rival.",
        speech_pattern="Precise and cutting. Uses formal speech as a weapon. Occasionally slips into sarcasm. Becomes less polished when genuinely emotional.",
        quirks="Adjusts her hair when nervous. Takes meticulous notes. Can't resist correcting people.",
        secrets="She's not as talented as everyone thinks—she works twice as hard. She's genuinely lonely. She admires Kira's defiance.",
        arc="From antagonist who's a product of her upbringing to ally who chooses her own path.",
        current_state="Annoyed that a Grounder is in her cohort. Curious despite herself. Determined to prove her superiority.",
        is_player_character=False,
    )

    char_manager.add_character(kira)
    char_manager.add_character(theron)
    char_manager.add_character(elena)

    return novel, char_manager


def run_demo():
    """Run a demonstration of the roleplay system."""
    from novel_roleplay.engine import RoleplayEngine
    from novel_roleplay.session import SessionManager

    print_header("Novel Roleplay Assistant - Demo")

    print("Creating demo novel: 'The Leyline Heir'")
    print("A fantasy story about a young woman discovering she's heir to forbidden magic.\n")

    novel, char_manager = create_demo_session()

    # Create engine
    engine = RoleplayEngine(novel, char_manager)
    engine.set_scene(
        "The grand entrance hall of the Crystal Spire academy. Towering windows let in afternoon light that catches on floating motes of magic. Students in fine robes mill about, many casting curious or disdainful glances at the newcomer in Grounder clothes.",
        "Crystal Spire Academy - Entrance Hall"
    )

    print("=" * 60)
    print("NOVEL CONTEXT")
    print("=" * 60)
    print(f"\nTitle: {novel.title}")
    print(f"Genre: {novel.genre.value}")
    print(f"\nWorld: {novel.world.name}")
    print(f"   {novel.world.description[:100]}...")
    print(f"\nThemes: {novel.themes}")
    print(f"\nCurrent Scene: {engine.current_location}")

    print("\n" + "=" * 60)
    print("CHARACTERS")
    print("=" * 60)

    for char in char_manager.get_all_characters():
        player_tag = " [PLAYER]" if char.is_player_character else " [NPC]"
        print(f"\n{char.name} - {char.role.value}{player_tag}")
        print(f"   {char.personality[:80]}...")

    print("\n" + "=" * 60)
    print("SCENE")
    print("=" * 60)
    print(f"\n{engine.scene_description}")

    print("\n" + "=" * 60)
    print("SAMPLE ROLEPLAY PROMPT")
    print("=" * 60)

    # Simulate a player action
    player_action = "*Kira straightens her worn jacket and forces herself to stop fidgeting. She scans the crowd, memorizing exits.* \"So this is where the Highborn learn to play with fire.\""

    print(f"\nPlayer Input:")
    print(f"  {player_action}")

    prompt = engine.generate_response_prompt(player_action)
    print(f"\n[Generated Prompt for AI Response]")
    print("-" * 40)
    print(prompt[:500] + "..." if len(prompt) > 500 else prompt)

    print("\n" + "=" * 60)
    print("SYSTEM PROMPT (Excerpt)")
    print("=" * 60)
    system = engine.build_system_prompt()
    print(system[:800] + "...")

    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
    print("\nThis demonstrates how the Novel Roleplay Assistant works:")
    print("1. You define your novel's world and characters")
    print("2. You play as your protagonist (Kira)")
    print("3. The AI plays the world, narrator, and all NPCs")
    print("4. The system maintains context for consistent storytelling")
    print("\nRun 'python main.py' to create your own novel!")


def main():
    """Main entry point with argument handling."""
    parser = argparse.ArgumentParser(
        description="Novel Roleplay Assistant - Roleplay your novel with AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python main.py          Start the interactive CLI
    python main.py --demo   Run a demonstration
        """
    )

    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a demo showing how the system works"
    )

    args = parser.parse_args()

    if args.demo:
        run_demo()
    else:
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
