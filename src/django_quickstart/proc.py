"""Subprocess helpers shared by scaffold and setup."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Sequence


class CommandError(Exception):
    """A subprocess exited non-zero. Carries the command for resumable hints."""

    def __init__(self, cmd: Sequence[str], returncode: int, output: str = "") -> None:
        self.cmd = list(cmd)
        self.returncode = returncode
        self.output = output
        super().__init__(f"Command failed ({returncode}): {' '.join(self.cmd)}")

    @property
    def command_str(self) -> str:
        return " ".join(self.cmd)


def run(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    capture: bool = True,
) -> str:
    """Run a command, raising CommandError on failure.

    With ``capture=False`` the child inherits stdio (needed for interactive
    commands like ``createsuperuser``).
    """
    try:
        result = subprocess.run(
            list(cmd),
            cwd=str(cwd) if cwd else None,
            capture_output=capture,
            text=True,
        )
    except FileNotFoundError as exc:  # executable missing
        raise CommandError(cmd, 127, str(exc)) from exc
    if result.returncode != 0:
        output = ""
        if capture:
            output = (result.stdout or "") + (result.stderr or "")
        raise CommandError(cmd, result.returncode, output.strip())
    return (result.stdout or "") if capture else ""
