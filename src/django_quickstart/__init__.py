"""django-quickstart: interactive CLI to scaffold Django projects.

Bootstraps a new project from kaajee/django-project-template: clone the
skeleton, strip git history, rename it, generate a fresh ``.env`` with a new
secret key, and (optionally) run the full ``uv`` setup so the project is ready
to run.
"""

__version__ = "0.1.0"

TEMPLATE_REPO = "https://github.com/kaajee/django-project-template"
TEMPLATE_DEFAULT_REF = "main"
