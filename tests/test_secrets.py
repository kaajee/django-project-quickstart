from django_quickstart.secrets import (
    SECRET_KEY_CHARS,
    SECRET_KEY_LENGTH,
    generate_secret_key,
)


def test_default_length():
    assert len(generate_secret_key()) == SECRET_KEY_LENGTH


def test_custom_length():
    assert len(generate_secret_key(80)) == 80


def test_charset_subset():
    key = generate_secret_key()
    assert set(key) <= set(SECRET_KEY_CHARS)


def test_keys_are_unique():
    keys = {generate_secret_key() for _ in range(100)}
    assert len(keys) == 100
