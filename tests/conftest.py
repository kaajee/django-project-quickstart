"""Shared fixtures: a minimal local template tree mirroring the real one."""

from __future__ import annotations

from pathlib import Path

import pytest

ENV_EXAMPLE = """\
# Copy to .env and fill in.
DJANGO_SETTINGS_MODULE=config.settings.dev
DJANGO_SECRET_KEY=change-me-to-a-long-random-string
DJANGO_DEBUG=true

# --- Database (PostgreSQL) ---
DATABASE_URL=postgres://postgres:postgres@db:5432/app
POSTGRES_DB=app
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# --- Datadog APM ---
DD_SERVICE=django-project-template
DD_ENV=production
"""

PYPROJECT = """\
[project]
name = "django-project-template"
version = "0.1.0"
requires-python = ">=3.13"
"""

README = """\
# Django Project Template

A production-grade Django template.

```
django-project-template/
├── apps/
└── config/
```
"""


@pytest.fixture
def template_dir(tmp_path: Path) -> Path:
    """Create a minimal stand-in for the real template and return its path."""
    src = tmp_path / "template"
    src.mkdir()
    (src / ".env.example").write_text(ENV_EXAMPLE)
    (src / "pyproject.toml").write_text(PYPROJECT)
    (src / "README.md").write_text(README)
    (src / "manage.py").write_text("# manage.py\n")
    # Things that must be ignored when copying.
    (src / ".git").mkdir()
    (src / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    (src / ".venv").mkdir()
    (src / ".venv" / "marker").write_text("should-not-copy\n")
    return src
