"""Create the project on disk: clone, strip git, rename, write .env, init git.

The template (kaajee/django-project-template) has no placeholders, so renaming
is a small set of scoped, literal replacements. The Django package dir is the
generic ``config/``, so no Python module is renamed.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from . import TEMPLATE_DEFAULT_REF, TEMPLATE_REPO
from .prompts import DB_SQLITE, Options
from .proc import CommandError, run
from .secrets import generate_secret_key

TEMPLATE_NAME = "django-project-template"
TEMPLATE_TITLE = "Django Project Template"
_COMMIT_MESSAGE = "Initial commit from django-project-template"

# Files/dirs never copied from a local template source.
_COPY_IGNORE = shutil.ignore_patterns(
    ".git",
    ".venv",
    "__pycache__",
    "*.pyc",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    "htmlcov",
    ".coverage",
)


def clone_template(
    directory: Path,
    *,
    ref: str = TEMPLATE_DEFAULT_REF,
    template_source: str | None = None,
) -> None:
    """Place a fresh copy of the template at ``directory``.

    With ``template_source`` (a local path) the tree is copied (used offline and
    in tests); otherwise the GitHub repo is shallow-cloned.
    """
    if template_source:
        src = Path(template_source).expanduser().resolve()
        if not src.is_dir():
            raise FileNotFoundError(f"Template source not found: {src}")
        shutil.copytree(src, directory, ignore=_COPY_IGNORE)
        return
    run(
        [
            "git",
            "clone",
            "--depth",
            "1",
            "--branch",
            ref,
            TEMPLATE_REPO,
            str(directory),
        ]
    )


def strip_git(directory: Path) -> None:
    """Remove inherited git history so the new project starts clean."""
    git_dir = directory / ".git"
    if git_dir.exists():
        shutil.rmtree(git_dir)


def rename_project(directory: Path, opts: Options) -> None:
    """Apply the scoped literal renames (pyproject name, README title/tree)."""
    _replace_in_file(
        directory / "pyproject.toml",
        f'name = "{TEMPLATE_NAME}"',
        f'name = "{opts.slug}"',
    )
    readme = directory / "README.md"
    _replace_in_file(readme, f"# {TEMPLATE_TITLE}", f"# {opts.title}")
    _replace_in_file(readme, f"{TEMPLATE_NAME}/", f"{opts.slug}/")


def generate_env(directory: Path, opts: Options) -> None:
    """Write ``.env`` from ``.env.example`` with a fresh secret and DB choice."""
    example = directory / ".env.example"
    lines = example.read_text().splitlines()
    out: list[str] = []
    secret = generate_secret_key()
    for line in lines:
        out.append(_transform_env_line(line, secret=secret, opts=opts))
    (directory / ".env").write_text("\n".join(out) + "\n")


def init_git(directory: Path) -> None:
    """Initialise a fresh git repo with one initial commit.

    Falls back to a neutral identity for the commit when the host has no git
    user configured, so scaffolding never fails on a fresh machine.
    """
    run(["git", "init"], cwd=directory)
    run(["git", "add", "-A"], cwd=directory)
    commit = ["git", *_identity_args(directory), "commit", "-m", _COMMIT_MESSAGE]
    run(commit, cwd=directory)


def create(opts: Options, *, ref: str, template_source: str | None) -> None:
    """Full scaffold pipeline (no dependency install — see ``setup``)."""
    clone_template(opts.directory, ref=ref, template_source=template_source)
    strip_git(opts.directory)
    rename_project(opts.directory, opts)
    generate_env(opts.directory, opts)
    if opts.init_git:
        init_git(opts.directory)


# --- helpers -------------------------------------------------------------


def _replace_in_file(path: Path, old: str, new: str) -> None:
    """Replace ``old`` with ``new`` in ``path`` if both file and text exist."""
    if not path.exists():
        return
    text = path.read_text()
    if old in text:
        path.write_text(text.replace(old, new))


def _transform_env_line(line: str, *, secret: str, opts: Options) -> str:
    if line.startswith("DJANGO_SECRET_KEY="):
        return f"DJANGO_SECRET_KEY={secret}"
    if line.startswith("DD_SERVICE="):
        return f"DD_SERVICE={opts.slug}"
    if opts.db == DB_SQLITE and _is_postgres_line(line):
        # Comment out so django-environ falls back to SQLite for host migrate.
        return f"# {line}"
    return line


def _is_postgres_line(line: str) -> bool:
    return line.startswith(("DATABASE_URL=", "POSTGRES_"))


def _identity_args(directory: Path) -> list[str]:
    """Return ``-c`` identity flags only when no git user is configured."""
    try:
        email = run(["git", "config", "user.email"], cwd=directory)
    except CommandError:
        email = ""
    if email.strip():
        return []
    return [
        "-c",
        "user.name=django-quickstart",
        "-c",
        "user.email=quickstart@example.com",
    ]
