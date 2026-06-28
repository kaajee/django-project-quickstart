"""Full-setup automation: provision Python, install deps, finalize the DB.

Runs only when the user opts in. Mirrors the template's Makefile targets via
``uv``. Each step is wrapped in a spinner; on failure we stop and surface the
exact command so the user can resume by hand (no silent failures).
"""

from __future__ import annotations

import shutil
from pathlib import Path

from . import console
from .console import status, step, warn
from .prompts import DB_SQLITE, Options
from .proc import CommandError, run

PYTHON_VERSION = "3.13"


def run_setup(opts: Options) -> bool:
    """Provision and finalize the project. Returns True if fully completed."""
    directory = opts.directory
    try:
        with status(f"Installing Python {PYTHON_VERSION} via uv"):
            run(["uv", "python", "install", PYTHON_VERSION])
        step(f"Python {PYTHON_VERSION} available")

        with status("Pinning project Python version"):
            run(["uv", "python", "pin", PYTHON_VERSION], cwd=directory)
        step(f"Pinned to Python {PYTHON_VERSION}")

        with status("Installing dependencies (uv sync --group dev)"):
            run(["uv", "sync", "--group", "dev"], cwd=directory)
        step("Dependencies installed")

        _finalize_database(opts)
    except CommandError as exc:
        _report_failure(exc, directory)
        return False
    return True


def _finalize_database(opts: Options) -> None:
    if opts.db == DB_SQLITE:
        with status("Applying migrations (SQLite)"):
            run(["uv", "run", "python", "manage.py", "migrate"], cwd=opts.directory)
        step("Database migrated")
        if opts.create_superuser:
            console.console.print("[cyan]Create your superuser:[/cyan]")
            # Interactive: inherit the TTY so the user can type credentials.
            run(
                ["uv", "run", "python", "manage.py", "createsuperuser"],
                cwd=opts.directory,
                capture=False,
            )
            step("Superuser created")
        return

    # Postgres: the `db` host only resolves inside Docker, so we don't migrate
    # on the host. Offer the Docker path instead.
    _finalize_postgres(opts)


def _finalize_postgres(opts: Options) -> None:
    if shutil.which("docker") is None:
        warn(
            "Postgres selected but Docker was not found. Start the stack later "
            "with `make up` once Docker is installed."
        )
        return
    warn(
        "Postgres uses the Docker stack. Migrations run inside the container "
        "via the entrypoint when you start it with `make up`."
    )


def _report_failure(exc: CommandError, directory: Path) -> None:
    console.error(f"Setup step failed: {exc.command_str}")
    if exc.output:
        console.console.print(f"[dim]{exc.output}[/dim]")
    console.console.print(
        f"You can resume manually:\n  [bold]cd {directory}[/bold]\n"
        f"  [bold]{exc.command_str}[/bold]"
    )
