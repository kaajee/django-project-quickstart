"""Secret-key generation that mirrors Django without importing Django.

``django.core.management.utils.get_random_secret_key()`` picks 50 characters
from a fixed charset using ``random.choice``. We reproduce the same shape but
use the ``secrets`` module for cryptographic strength.
"""

from __future__ import annotations

import secrets

# Identical to Django's RANDOM_STRING_CHARS for SECRET_KEY generation.
SECRET_KEY_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)"
SECRET_KEY_LENGTH = 50


def generate_secret_key(length: int = SECRET_KEY_LENGTH) -> str:
    """Return a cryptographically random Django-style SECRET_KEY."""
    return "".join(secrets.choice(SECRET_KEY_CHARS) for _ in range(length))
