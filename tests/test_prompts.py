from pathlib import Path

import pytest

from django_quickstart.prompts import (
    DB_SQLITE,
    Options,
    PromptError,
    _collect_noninteractive,
    resolve_directory,
    slugify,
    validate_name,
)


@pytest.mark.parametrize("name", ["my_app", "My-App", "a", "Proj123", "x_y-z"])
def test_validate_name_accepts(name):
    assert validate_name(name) is None


@pytest.mark.parametrize("name", ["", "   ", "1app", "-app", "my app", "app!", "a.b"])
def test_validate_name_rejects(name):
    assert validate_name(name) is not None


def test_slugify():
    assert slugify("My_App Name") == "my-app-name"
    assert slugify("Already-Slug") == "already-slug"


def test_title_derivation():
    opts = Options(
        name="my_cool-app",
        directory=Path("/tmp/x"),
        db=DB_SQLITE,
        run_setup=False,
        create_superuser=False,
        init_git=False,
    )
    assert opts.title == "My Cool App"
    assert opts.slug == "my-cool-app"


def test_resolve_directory_default(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert resolve_directory("foo", None) == (tmp_path / "foo").resolve()


def test_resolve_directory_explicit(tmp_path):
    target = tmp_path / "custom"
    assert resolve_directory("foo", str(target)) == target.resolve()


def test_noninteractive_requires_name():
    with pytest.raises(PromptError):
        _collect_noninteractive(
            name=None,
            directory=None,
            db="sqlite",
            run_setup=False,
            create_superuser=False,
            init_git=False,
        )


def test_noninteractive_rejects_existing_dir(tmp_path):
    existing = tmp_path / "taken"
    existing.mkdir()
    with pytest.raises(PromptError):
        _collect_noninteractive(
            name="taken",
            directory=str(existing),
            db="sqlite",
            run_setup=False,
            create_superuser=False,
            init_git=False,
        )


def test_noninteractive_happy_path(tmp_path):
    target = tmp_path / "app"
    opts = _collect_noninteractive(
        name="app",
        directory=str(target),
        db=None,  # defaults to sqlite
        run_setup=True,
        create_superuser=True,
        init_git=True,
    )
    assert opts.db == DB_SQLITE
    assert opts.directory == target.resolve()
    assert opts.run_setup and opts.create_superuser and opts.init_git
