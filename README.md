# django-quickstart

An interactive command-line tool that scaffolds a new Django project from
[kaajee/django-project-template](https://github.com/kaajee/django-project-template)
— a production-grade hybrid Django skeleton (DRF API + HTMX/Bootstrap UI,
allauth, Celery, observability, `uv`-managed, Python 3.13, Django 5.2).

It runs **preflight checks** (uv, git, Python), takes your input interactively,
then clones the template, strips its git history, renames it, writes a fresh
`.env` with a brand-new `SECRET_KEY`, initialises a clean git repo, and
(optionally) runs the full `uv` setup so the project is ready to run.

## Requirements

- [`uv`](https://docs.astral.sh/uv/) — provisions Python 3.13 and installs deps
- `git`

The host does **not** need Python 3.13: the tool installs it through `uv`.

## Usage

Run without installing (from a checkout of this repo):

```bash
uvx --from . django-quickstart
```

Or install it as a tool:

```bash
uv tool install .
django-quickstart
```

### Interactive

```
$ django-quickstart
? Project name: my_app
? Target directory: ./my_app
? Database: SQLite (local, no services)
? Run full setup now? Yes
✔ Project created at /path/to/my_app
✔ Dependencies installed
✔ Database migrated
```

### Non-interactive (scriptable)

```bash
django-quickstart --no-input --name my_app --db sqlite --dir ./my_app
```

## Flags

| Flag | Description |
|------|-------------|
| `--name`, `-n` | Project name (letters first, then letters/digits/`-`/`_`). |
| `--dir`, `-d` | Target directory (default `./<name>`). |
| `--db` | `sqlite` (local) or `postgres` (Docker stack). |
| `--setup / --no-setup` | Run full setup (`uv sync` + migrate). Default on. |
| `--superuser / --no-superuser` | Create a superuser after migrate (SQLite). |
| `--git / --no-git` | Initialise a fresh git repo with a first commit. Default on. |
| `--no-input` | Never prompt; use flags/defaults. Requires `--name`. |
| `--ref` | Template git branch/tag to clone (default `main`). |
| `--version` | Print version and exit. |

## Database modes

- **SQLite** — `.env` has `DATABASE_URL` commented out so Django falls back to
  SQLite; setup runs `migrate` directly on the host.
- **Postgres** — `.env` keeps the Docker `db` host; the host does **not**
  migrate (that host only resolves inside Docker). Start everything with
  `make up`, which migrates inside the container.

## Development

```bash
uv sync --group dev
uv run pytest
```

Tests run fully offline using the hidden `--template-source <path>` flag, which
copies a local template tree instead of cloning from GitHub.

## License

MIT
