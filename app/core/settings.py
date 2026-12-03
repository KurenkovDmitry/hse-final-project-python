"""Настройки."""

import os
from pathlib import Path

from pydantic import BaseModel, Field

MAX_STUDENT_ID = 2_147_483_647
CACHE_TTL_SECONDS = 60


class Settings(BaseModel):
    """Проверка параметров."""

    redis_url: str = Field(
        default="redis://127.0.0.1:6379/0",
        min_length=1,
        pattern=r"^redis://([^/]+)/([^/]+)/?$",
    )
    csv_import_root: Path = Path.cwd()


def load_settings() -> Settings:
    """Чтение."""
    return Settings(
        redis_url=os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"),
        csv_import_root=Path(
            os.environ.get("CSV_IMPORT_ROOT", str(Path.cwd()))
        ).resolve(strict=True),
    )
