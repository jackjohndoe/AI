"""CLI interface for MIDE."""

import sys
import argparse
import uuid
from typing import Optional
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.syntax import Syntax
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

from mide.core import MIDE
from mide.config import Config


class MIDECLI:
    """Command-line interface for MIDE."""
    
    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None):
        """Initialize CLI.
        
        Args:
            provider: API provider
            model: Model name
        """
        self.console = Console()
        self.mide = MIDE(provider=provider, model=model)
        self.running = True
    
    def print_welcome(self):
        """Print welcome message."""
        welcome = Panel.fit(
            "[bold cyan]MIDE[/bold cyan] - Your Friendly Nigerian AI Assistant\n"
            "[dim]Oya, let's chat! Type 'help' for commands, 'exit' to quit[/dim]\n"
            "[dim]Say 'MIDE' to get my attention![/dim]",
            border_style="cyan"
        )
        self.console.print(welcome)
    
    def print_help(self):
        """Print help message."""
        help_text = """
[bold]Commands:[/bold]
  [cyan]help[/cyan]              - Show this help message
  [cyan]exit[/cyan] / [cyan]quit[/cyan]      - Exit MIDE
  [cyan]clear[/cyan]             - Clear conversation history
  [cyan]new[/cyan]               - Start a new conversation
  [cyan]history[/cyan]           - Show conversation history
  [cyan]config[/cyan]            - Show current configuration
  [cyan]/file <path>[/cyan]      - Include a file in your next message

[bold]Usage:[/bold]
  Simply type your message and press Enter.
  Use Ctrl+C to interrupt a response.
  Use /file <path> before your message to include file content.
        """
        self.console.print(Panel(help_text, title="Help", border_style="cyan"))
    
    def print_config(self):
        """Print current configuration."""
        config_text = f"""
[bold]Provider:[/bold] {self.mide.api_client.provider}
[bold]Model:[/bold] {self.mide.api_client.model}
[bold]Temperature:[/bold] {Config.TEMPERATURE}
[bold]Max Tokens:[/bold] {Config.MAX_TOKENS}
[bold]Session ID:[/bold] {self.mide.session_id}
        """
        self.console.print(Panel(config_text, title="Configuration", border_style="cyan"))
    
    def print_history(self):
        """Print conversation history."""
        history = self.mide.get_conversation_history()
        if not history:
            self.console.print("[dim]No conversation history[/dim]")
            return
        
        for msg in history:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            
            if role == "system":
                continue  # Skip system messages in display
            elif role == "user":
                self.console.print(f"[bold green]You:[/bold green] {content}")
            elif role == "assistant":
                self.console.print(f"[bold blue]MIDE:[/bold blue]")
                self._print_message(content)
    
    def _print_message(self, content: str):
        """Print a message with markdown formatting.
        
        Args:
            content: Message content
        """
        try:
            # Try to render as markdown
            md = Markdown(content)
            self.console.print(md)
        except Exception:
            # Fallback to plain text
            self.console.print(content)
    
    def handle_command(self, command: str) -> bool:
        """Handle a command.
        
        Args:
            command: Command string
            
        Returns:
            True if command was handled, False otherwise
        """
        command = command.strip().lower()
        
        if command in ["exit", "quit"]:
            self.console.print("[yellow]Goodbye![/yellow]")
            self.running = False
            return True
        
        if command == "help":
            self.print_help()
            return True
        
        if command == "clear":
            self.mide.clear_conversation()
            self.console.print("[green]Conversation cleared[/green]")
            return True
        
        if command == "new":
            self.mide.switch_session(str(uuid.uuid4()))
            self.console.print("[green]New conversation started[/green]")
            return True
        
        if command == "history":
            self.print_history()
            return True
        
        if command == "config":
            self.print_config()
            return True
        
        return False
    
    def process_message(self, user_input: str):
        """Process a user message.
        
        Args:
            user_input: User's input
        """
        # Check for file command
        file_paths = []
        if user_input.startswith("/file "):
            parts = user_input.split("\n", 1)
            file_path = parts[0].replace("/file ", "").strip()
            file_paths.append(file_path)
            user_message = parts[1] if len(parts) > 1 else ""
        else:
            user_message = user_input
        
        if not user_message.strip() and not file_paths:
            return
        
        # Validate files
        for file_path in file_paths:
            is_valid, error = self.mide.file_handler.validate_file(file_path)
            if not is_valid:
                self.console.print(f"[red]Error: {error}[/red]")
                return
        
        # Show user message
        self.console.print(f"[bold green]You:[/bold green] {user_message if user_message else '(with file)'}")
        
        # Stream response
        self.console.print("[bold blue]MIDE:[/bold blue]")
        try:
            response = ""
            for chunk in self.mide.chat_stream(user_message, file_paths):
                response += chunk
                self.console.print(chunk, end="")
            self.console.print()  # New line after response
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Response interrupted[/yellow]")
        except Exception as e:
            self.console.print(f"\n[red]Error: {str(e)}[/red]")
    
    def run(self):
        """Run the CLI interface."""
        self.print_welcome()
        
        # Validate API keys
        is_valid, error = Config.validate_api_keys()
        if not is_valid:
            self.console.print(f"[red]Configuration Error: {error}[/red]")
            self.console.print("[yellow]Please set your API keys in .env file or environment variables[/yellow]")
            return
        
        while self.running:
            try:
                user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")
                
                if not user_input.strip():
                    continue
                
                # Check if it's a command
                if user_input.startswith("/") or user_input.lower() in ["help", "exit", "quit", "clear", "new", "history", "config"]:
                    if not self.handle_command(user_input):
                        self.console.print("[yellow]Unknown command. Type 'help' for help.[/yellow]")
                else:
                    self.process_message(user_input)
            
            except KeyboardInterrupt:
                self.console.print("\n[yellow]Use 'exit' to quit[/yellow]")
            except EOFError:
                self.console.print("\n[yellow]Goodbye![/yellow]")
                break
            except Exception as e:
                self.console.print(f"[red]Error: {str(e)}[/red]")


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(description="MIDE - AI Assistant CLI")
    parser.add_argument("--provider", choices=["openai", "anthropic"], help="API provider")
    parser.add_argument("--model", help="Model name")
    
    args = parser.parse_args()
    
    cli = MIDECLI(provider=args.provider, model=args.model)
    cli.run()


if __name__ == "__main__":
    main()

