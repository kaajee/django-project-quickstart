from pathlib import Path

from django_quickstart import scaffold
from django_quickstart.prompts import DB_POSTGRES, DB_SQLITE, Options


def _opts(directory: Path, db: str, *, init_git: bool = False) -> Options:
    return Options(
        name="my_app",
        directory=directory,
        db=db,
        run_setup=False,
        create_superuser=False,
        init_git=init_git,
    )


def test_clone_copies_and_ignores_vcs(template_dir, tmp_path):
    dest = tmp_path / "out"
    scaffold.clone_template(dest, template_source=str(template_dir))
    assert (dest / "pyproject.toml").exists()
    assert not (dest / ".git").exists()  # ignored by copytree
    assert not (dest / ".venv").exists()


def test_strip_git_removes_history(tmp_path):
    d = tmp_path / "proj"
    (d / ".git").mkdir(parents=True)
    (d / ".git" / "HEAD").write_text("x")
    scaffold.strip_git(d)
    assert not (d / ".git").exists()


def test_rename_project(template_dir, tmp_path):
    dest = tmp_path / "out"
    scaffold.clone_template(dest, template_source=str(template_dir))
    scaffold.rename_project(dest, _opts(dest, DB_SQLITE))

    pyproject = (dest / "pyproject.toml").read_text()
    assert 'name = "my-app"' in pyproject
    assert "django-project-template" not in pyproject

    readme = (dest / "README.md").read_text()
    assert "# My App" in readme
    assert "my-app/" in readme
    assert "django-project-template" not in readme


def test_generate_env_sqlite(template_dir, tmp_path):
    dest = tmp_path / "out"
    scaffold.clone_template(dest, template_source=str(template_dir))
    scaffold.generate_env(dest, _opts(dest, DB_SQLITE))

    env = (dest / ".env").read_text()
    assert "DJANGO_SECRET_KEY=change-me-to-a-long-random-string" not in env
    assert "DJANGO_SECRET_KEY=" in env
    assert "DD_SERVICE=my-app" in env
    # SQLite: postgres lines commented out.
    assert "# DATABASE_URL=postgres://" in env
    assert "# POSTGRES_DB=app" in env


def test_generate_env_postgres_keeps_db(template_dir, tmp_path):
    dest = tmp_path / "out"
    scaffold.clone_template(dest, template_source=str(template_dir))
    scaffold.generate_env(dest, _opts(dest, DB_POSTGRES))

    env = (dest / ".env").read_text()
    assert "DATABASE_URL=postgres://postgres:postgres@db:5432/app" in env
    assert "# DATABASE_URL=" not in env
    assert "DD_SERVICE=my-app" in env


def test_secret_is_unique_per_generation(template_dir, tmp_path):
    secrets_seen = set()
    for i in range(3):
        dest = tmp_path / f"out{i}"
        scaffold.clone_template(dest, template_source=str(template_dir))
        scaffold.generate_env(dest, _opts(dest, DB_SQLITE))
        for line in (dest / ".env").read_text().splitlines():
            if line.startswith("DJANGO_SECRET_KEY="):
                secrets_seen.add(line)
    assert len(secrets_seen) == 3


def test_create_full_pipeline_with_git(template_dir, tmp_path):
    dest = tmp_path / "out"
    opts = _opts(dest, DB_SQLITE, init_git=True)
    scaffold.create(opts, ref="main", template_source=str(template_dir))

    assert (dest / ".env").exists()
    assert 'name = "my-app"' in (dest / "pyproject.toml").read_text()
    # Fresh git repo with exactly one commit.
    from django_quickstart.proc import run

    log = run(["git", "log", "--oneline"], cwd=dest)
    assert log.count("\n") == 1
    assert "Initial commit" in log
