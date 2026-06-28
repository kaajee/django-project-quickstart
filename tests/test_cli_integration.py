"""Offline end-to-end test of the CLI against a local template (no network)."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from django_quickstart.cli import app

runner = CliRunner()


def test_cli_scaffolds_offline(template_dir, tmp_path):
    dest = tmp_path / "demo_app"
    result = runner.invoke(
        app,
        [
            "--no-input",
            "--name",
            "demo_app",
            "--db",
            "sqlite",
            "--dir",
            str(dest),
            "--no-setup",
            "--template-source",
            str(template_dir),
        ],
    )

    assert result.exit_code == 0, result.output
    assert dest.exists()
    assert not (dest / ".venv").exists()  # ignored during copy
    # Fresh git repo (default --git), inherited history stripped.
    assert (dest / ".git" / "HEAD").exists()
    assert (dest / ".env").exists()

    env = (dest / ".env").read_text()
    assert "change-me-to-a-long-random-string" not in env
    assert 'name = "demo-app"' in (dest / "pyproject.toml").read_text()


def test_cli_rejects_bad_db(template_dir, tmp_path):
    result = runner.invoke(
        app,
        ["--no-input", "--name", "x", "--db", "mysql", "--template-source", str(template_dir)],
    )
    assert result.exit_code == 2
    assert "Invalid --db" in result.output


def test_cli_no_input_requires_name(tmp_path):
    result = runner.invoke(app, ["--no-input", "--db", "sqlite"])
    assert result.exit_code == 2
    assert "--name is required" in result.output


def test_cli_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert "django-quickstart" in result.output
