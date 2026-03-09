from __future__ import annotations

IGNORED_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".idea",
    ".next",
    "dist",
    "build",
}

ENTRYPOINT_CANDIDATES = [
    "main.py",
    "app.py",
    "manage.py",
    "wsgi.py",
    "asgi.py",
]

IMPORTANT_FILES = {
    "requirements.txt",
    "pyproject.toml",
    "Pipfile",
    "poetry.lock",
    "README.md",
    ".env",
    ".env.example",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "manage.py",
    "package.json",
    "pytest.ini",
    "tox.ini",
}
