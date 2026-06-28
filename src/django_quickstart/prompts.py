"""Interactive prompts, input validation, and the resolved options object.

``collect()`` merges command-line flags with interactive questionary prompts.
In ``--no-input`` mode it never prompts and relies on flags/defaults, which makes
the tool scriptable and testable.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import questionary

from .console import error

# Project name: starts with a letter, then letters/digits/_/- (no spaces).
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")

DB_POSTGRES = "postgres"
DB_SQLITE = "sqlite"


class PromptError(Exception):
    """Raised when required input is missing or invalid in non-interactive mode."""


@dataclass
class Options:
    name: str
    directory: Path
    db: str
    run_setup: bool
    create_superuser: bool
    init_git: bool

    @property
    def slug(self) -> str:
        """PEP 503-ish distribution name: lowercase, spaces/underscores -> hyphens."""
        return slugify(self.name)

    @property
    def title(self) -> str:
        """Human title for the README, e.g. 'my_app' -> 'My App'."""
        words = re.split(r"[-_\s]+", self.name.strip())
        return " ".join(w.capitalize() for w in words if w)


def validate_name(name: str) -> str | None:
    """Return an error string if invalid, else None."""
    if not name or not name.strip():
        return "Project name cannot be empty."
    if not NAME_RE.match(name):
        return (
            "Use a letter first, then letters, digits, '-' or '_' "
            "(no spaces or other symbols)."
        )
    return None


def slugify(name: str) -> str:
    return re.sub(r"[-_\s]+", "-", name.strip().lower()).strip("-")


def resolve_directory(name: str, directory: str | None) -> Path:
    base = Path(directory) if directory else Path.cwd() / name
    return base.expanduser().resolve()


def _ensure_target_free(path: Path) -> str | None:
    if path.exists():
        return f"Target directory already exists: {path}"
    return None


def collect(
    *,
    name: str | None,
    directory: str | None,
    db: str | None,
    run_setup: bool,
    create_superuser: bool | None,
    init_git: bool,
    no_input: bool,
) -> Options:
    """Resolve all options, prompting interactively unless ``no_input`` is set."""
    if no_input:
        return _collect_noninteractive(
            name=name,
            directory=directory,
            db=db,
            run_setup=run_setup,
            create_superuser=create_superuser,
            init_git=init_git,
        )
    return _collect_interactive(
        name=name,
        directory=directory,
        db=db,
        run_setup=run_setup,
        create_superuser=create_superuser,
        init_git=init_git,
    )


def _collect_noninteractive(
    *,
    name: str | None,
    directory: str | None,
    db: str | None,
    run_setup: bool,
    create_superuser: bool | None,
    init_git: bool,
) -> Options:
    if not name:
        raise PromptError("--name is required in --no-input mode.")
    err = validate_name(name)
    if err:
        raise PromptError(err)
    target = resolve_directory(name, directory)
    err = _ensure_target_free(target)
    if err:
        raise PromptError(err)
    return Options(
        name=name,
        directory=target,
        db=db or DB_SQLITE,
        run_setup=run_setup,
        create_superuser=bool(create_superuser),
        init_git=init_git,
    )


def _collect_interactive(
    *,
    name: str | None,
    directory: str | None,
    db: str | None,
    run_setup: bool,
    create_superuser: bool | None,
    init_git: bool,
) -> Options:
    # Project name (validated live).
    if name and validate_name(name) is None:
        chosen_name = name
    else:
        if name:
            error(validate_name(name) or "Invalid name.")
        chosen_name = questionary.text(
            "Project name:",
            validate=lambda v: validate_name(v) is None or (validate_name(v) or ""),
        ).ask()
    _abort_if_cancelled(chosen_name)

    # Target directory, re-prompting until it is free.
    default_dir = directory or str(Path.cwd() / chosen_name)
    while True:
        raw_dir = questionary.text("Target directory:", default=default_dir).ask()
        _abort_if_cancelled(raw_dir)
        target = resolve_directory(chosen_name, raw_dir)
        conflict = _ensure_target_free(target)
        if conflict is None:
            break
        error(conflict)
        default_dir = str(target.parent / f"{chosen_name}-new")

    # Database.
    if db not in (DB_POSTGRES, DB_SQLITE):
        db = questionary.select(
            "Database:",
            choices=[
                questionary.Choice("Postgres (Docker stack)", value=DB_POSTGRES),
                questionary.Choice("SQLite (local, no services)", value=DB_SQLITE),
            ],
        ).ask()
        _abort_if_cancelled(db)

    # Full setup + superuser.
    do_setup = run_setup
    if run_setup:
        do_setup = questionary.confirm(
            "Run full setup now (uv install + migrate)?", default=True
        ).ask()
        _abort_if_cancelled(do_setup)

    make_superuser = bool(create_superuser)
    if do_setup and db == DB_SQLITE and create_superuser is None:
        make_superuser = questionary.confirm(
            "Create a superuser after migrate?", default=False
        ).ask()
        _abort_if_cancelled(make_superuser)

    return Options(
        name=chosen_name,
        directory=target,
        db=db,
        run_setup=do_setup,
        create_superuser=make_superuser,
        init_git=init_git,
    )


def _abort_if_cancelled(value: object) -> None:
    """questionary returns None when the user hits Ctrl-C / ESC."""
    if value is None:
        raise PromptError("Cancelled.")
