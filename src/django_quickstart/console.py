"""Shared Rich console and small presentation helpers."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def banner() -> None:
    """Print the tool's intro banner."""
    title = Text("django-quickstart", style="bold cyan")
    subtitle = Text(
        "Scaffold a new Django project from django-project-template",
        style="dim",
    )
    console.print(Panel.fit(Text.assemble(title, "\n", subtitle), border_style="cyan"))


def step(message: str) -> None:
    """Print a completed step line."""
    console.print(f"[green]✔[/green] {message}")


def info(message: str) -> None:
    console.print(f"[cyan]ℹ[/cyan] {message}")


def warn(message: str) -> None:
    console.print(f"[yellow]⚠[/yellow] {message}")


def error(message: str) -> None:
    console.print(f"[red]✗[/red] {message}")


@contextmanager
def status(message: str) -> Iterator[None]:
    """Show a spinner while a long-running step executes."""
    with console.status(f"[cyan]{message}[/cyan]", spinner="dots"):
        yield


def success_panel(title: str, body: str) -> None:
    console.print(Panel(body, title=title, border_style="green", title_align="left"))
