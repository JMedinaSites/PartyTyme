#!/usr/bin/env python3
"""
Example AI Integration for Novel Roleplay Assistant

This example shows how to integrate the Novel Roleplay Assistant with
various AI providers. Uncomment and configure the provider you want to use.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from novel_roleplay.cli import NovelRoleplayCLI


# ============================================================================
# Option 1: Anthropic Claude Integration
# ============================================================================
def create_claude_handler():
    """
    Create a response handler using Anthropic's Claude API.

    Requires: pip install anthropic
    Set environment variable: ANTHROPIC_API_KEY
    """
    try:
        import anthropic
    except ImportError:
        print("Please install anthropic: pip install anthropic")
        return None

    client = anthropic.Anthropic()

    def handler(prompt: str, system_prompt: str = "") -> str:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

    return handler


# ============================================================================
# Option 2: OpenAI Integration
# ============================================================================
def create_openai_handler():
    """
    Create a response handler using OpenAI's API.

    Requires: pip install openai
    Set environment variable: OPENAI_API_KEY
    """
    try:
        from openai import OpenAI
    except ImportError:
        print("Please install openai: pip install openai")
        return None

    client = OpenAI()

    def handler(prompt: str, system_prompt: str = "") -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            max_tokens=1024,
        )
        return response.choices[0].message.content

    return handler


# ============================================================================
# Option 3: Local LLM (Ollama) Integration
# ============================================================================
def create_ollama_handler(model: str = "llama2"):
    """
    Create a response handler using Ollama for local LLMs.

    Requires: Ollama installed and running (https://ollama.ai)
    """
    import requests

    def handler(prompt: str, system_prompt: str = "") -> str:
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,
                "prompt": full_prompt,
                "stream": False,
            }
        )
        return response.json()["response"]

    return handler


# ============================================================================
# Custom CLI with AI Integration
# ============================================================================
class AINovelRoleplayCLI(NovelRoleplayCLI):
    """Extended CLI with proper AI integration."""

    def __init__(self, ai_handler):
        super().__init__()
        self.ai_handler = ai_handler

    def roleplay_loop(self):
        """Override roleplay loop to use AI handler."""
        from novel_roleplay.cli import clear_screen, print_header

        clear_screen()
        print_header(f"Roleplay: {self.current_session.novel_title}")

        engine = self.current_session.engine

        # Get system prompt once
        system_prompt = engine.build_system_prompt()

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

            # Generate AI response
            print("\n[Generating response...]")

            prompt = engine.generate_response_prompt(player_input)

            try:
                response = self.ai_handler(prompt, system_prompt)
                engine.add_narrator_response(response)
                print(f"\n{response}")
            except Exception as e:
                print(f"\n[Error generating response: {e}]")
                print("Your action has been saved. Try again or use /back to exit.")

            # Auto-save periodically
            if len(engine.history) % 5 == 0:
                self.save_current_session()


def main():
    """Main entry point with AI integration."""
    print("Novel Roleplay Assistant - AI Integration")
    print("=" * 50)
    print("\nSelect AI Provider:")
    print("  1. Anthropic Claude")
    print("  2. OpenAI GPT-4")
    print("  3. Ollama (Local)")
    print("  4. No AI (Manual Mode)")

    choice = input("\nChoice [1-4]: ").strip()

    handler = None

    if choice == "1":
        handler = create_claude_handler()
        if not handler:
            print("Failed to initialize Claude. Running in manual mode.")
    elif choice == "2":
        handler = create_openai_handler()
        if not handler:
            print("Failed to initialize OpenAI. Running in manual mode.")
    elif choice == "3":
        model = input("Ollama model name [llama2]: ").strip() or "llama2"
        handler = create_ollama_handler(model)
    elif choice == "4":
        print("Running in manual mode - you'll provide responses.")
    else:
        print("Invalid choice. Running in manual mode.")

    if handler:
        cli = AINovelRoleplayCLI(handler)
    else:
        cli = NovelRoleplayCLI()

    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        if cli.current_session:
            cli.save_current_session()


if __name__ == "__main__":
    main()
