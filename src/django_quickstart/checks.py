"""Preflight environment checks.

Verifies the host has what the tool needs (``uv``, ``git``) before any work
starts, and reports the host Python for information only. The template targets
Python >=3.13, but the tool provisions that through ``uv`` rather than
requiring it on the host.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass

from rich.table import Table

from .console import console

UV_INSTALL_HINT = "curl -LsSf https://astral.sh/uv/install.sh | sh"
GIT_INSTALL_HINT = "install git via your package manager (e.g. apt install git)"


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str
    required: bool = True
    hint: str = ""


def _tool_version(executable: str, *args: str) -> str | None:
    """Return the trimmed version output of a tool, or None if it is missing."""
    if shutil.which(executable) is None:
        return None
    try:
        out = subprocess.run(
            [executable, *args],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return (out.stdout or out.stderr).strip()


def check_uv() -> CheckResult:
    version = _tool_version("uv", "--version")
    if version is None:
        return CheckResult("uv", False, "not found", hint=UV_INSTALL_HINT)
    return CheckResult("uv", True, version)


def check_git() -> CheckResult:
    version = _tool_version("git", "--version")
    if version is None:
        return CheckResult("git", False, "not found", hint=GIT_INSTALL_HINT)
    return CheckResult("git", True, version)


def check_python() -> CheckResult:
    version = _tool_version("python3", "--version") or "unknown"
    # Informational only: uv installs 3.13 for the project when needed.
    return CheckResult("python3 (host)", True, version, required=False)


def collect() -> list[CheckResult]:
    return [check_uv(), check_git(), check_python()]


def render(results: list[CheckResult]) -> None:
    table = Table(title="Preflight checks", title_justify="left", show_edge=False)
    table.add_column("Requirement")
    table.add_column("Status")
    table.add_column("Detail")
    for r in results:
        mark = "[green]✔[/green]" if r.ok else "[red]✗[/red]"
        table.add_row(r.name, mark, r.detail)
    console.print(table)


def run() -> bool:
    """Run all checks, render them, and report whether required checks passed.

    Prints install hints for any failed required check.
    """
    results = collect()
    render(results)
    failed = [r for r in results if r.required and not r.ok]
    for r in failed:
        console.print(f"[red]Missing {r.name}.[/red] Try: [bold]{r.hint}[/bold]")
    return not failed
