"""Typer entry point: orchestrates checks -> prompts -> scaffold -> setup."""

from __future__ import annotations

from typing import Optional

import typer

from . import TEMPLATE_DEFAULT_REF, __version__, checks, console, scaffold
from .prompts import DB_POSTGRES, DB_SQLITE, Options, PromptError, collect
from .setup import run_setup

app = typer.Typer(add_completion=False, no_args_is_help=False)


def _version_callback(value: bool) -> None:
    if value:
        console.console.print(f"django-quickstart {__version__}")
        raise typer.Exit()


@app.callback(invoke_without_command=True)
def main(
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Project name."),
    directory: Optional[str] = typer.Option(
        None, "--dir", "-d", help="Target directory (default ./<name>)."
    ),
    db: Optional[str] = typer.Option(
        None, "--db", help="Database: 'postgres' or 'sqlite'."
    ),
    setup: bool = typer.Option(
        True, "--setup/--no-setup", help="Run full setup (uv install + migrate)."
    ),
    superuser: Optional[bool] = typer.Option(
        None, "--superuser/--no-superuser", help="Create a superuser (SQLite setup)."
    ),
    git: bool = typer.Option(
        True, "--git/--no-git", help="Initialise a fresh git repo with a commit."
    ),
    no_input: bool = typer.Option(
        False, "--no-input", help="Never prompt; use flags/defaults (scriptable)."
    ),
    ref: str = typer.Option(
        TEMPLATE_DEFAULT_REF, "--ref", help="Template git branch/tag to clone."
    ),
    template_source: Optional[str] = typer.Option(
        None,
        "--template-source",
        help="Local template path instead of cloning (offline/testing).",
        hidden=True,
    ),
    _version: bool = typer.Option(
        False, "--version", callback=_version_callback, is_eager=True, help="Show version."
    ),
) -> None:
    """Scaffold a new Django project from django-project-template."""
    console.banner()

    if db is not None and db not in (DB_POSTGRES, DB_SQLITE):
        console.error(f"Invalid --db '{db}'. Use 'postgres' or 'sqlite'.")
        raise typer.Exit(code=2)

    if not checks.run():
        raise typer.Exit(code=1)

    try:
        opts = collect(
            name=name,
            directory=directory,
            db=db,
            run_setup=setup,
            create_superuser=superuser,
            init_git=git,
            no_input=no_input,
        )
    except PromptError as exc:
        console.error(str(exc))
        raise typer.Exit(code=2)

    _print_summary(opts)

    try:
        with console.status("Creating project"):
            scaffold.create(opts, ref=ref, template_source=template_source)
    except Exception as exc:  # surface clone/copy/git errors cleanly
        console.error(f"Scaffolding failed: {exc}")
        raise typer.Exit(code=1)

    console.step(f"Project created at {opts.directory}")
    if opts.init_git:
        console.step("Initialised git repository with initial commit")

    setup_completed = True
    if opts.run_setup:
        setup_completed = run_setup(opts)

    _print_next_steps(opts, setup_completed=setup_completed)


def _print_summary(opts: Options) -> None:
    console.info(
        f"Creating [bold]{opts.name}[/bold] "
        f"(package '{opts.slug}') -> {opts.directory}  •  db: {opts.db}"
    )


def _print_next_steps(opts: Options, *, setup_completed: bool) -> None:
    cd = f"cd {opts.directory}"
    lines = [f"  {cd}"]
    if not setup_completed:
        lines.append("  uv sync --group dev   # finish dependency install")
    if opts.db == DB_SQLITE:
        if not setup_completed:
            lines.append("  uv run python manage.py migrate")
        lines.append("  make run              # http://127.0.0.1:8000/")
    else:
        lines.append("  make up               # start Docker stack (web/db/redis)")
    lines.append("")
    lines.append("Useful URLs: /api/docs/ (OpenAPI), /crm/users/, /healthz/")
    console.success_panel("Next steps", "\n".join(lines))
