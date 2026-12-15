"""Settings read from environment variables, so no secret lives in the code."""

import os
import secrets
from pathlib import Path
from collections.abc import Mapping
from dataclasses import dataclass

# Next to the backend folder, so it does not matter where the server is started.
DEFAULT_DATABASE_URL = f"sqlite:///{Path(__file__).resolve().parent.parent / 'dsa_lab.db'}"


@dataclass(frozen=True)
class Settings:
    database_url: str
    secret_key: str
    cookie_secure: bool
    allowed_origins: tuple[str, ...]
    session_days: int = 14


def normalize_database_url(url: str) -> str:
    """Hosts hand out `postgres://...`; SQLAlchemy needs the psycopg driver named."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    env = os.environ if env is None else env
    origins = [o.strip() for o in env.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
    return Settings(
        database_url=normalize_database_url(env.get("DATABASE_URL", DEFAULT_DATABASE_URL)),
        # Without SECRET_KEY a random key is made on each start, which only
        # means open quizzes stop working after a restart.
        secret_key=env.get("SECRET_KEY") or secrets.token_hex(32),
        cookie_secure=env.get("COOKIE_SECURE", "false").lower() == "true",
        allowed_origins=tuple(origins),
    )
