"""Фоновый импорт CSV."""

import csv
import logging
from collections.abc import Callable
from functools import partial
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.container import get_settings, get_student_repository
from app.core.settings import Settings
from app.infrastracture.persistence.students import StudentRepository
from app.presentation.api.schemas.jobs import CsvImport, StudentBatchDelete

router = APIRouter()
Repository = Annotated[StudentRepository, Depends(get_student_repository)]
Configuration = Annotated[Settings, Depends(get_settings)]
logger = logging.getLogger(__name__)


def run_background(operation: Callable[[], int]) -> None:
    """Запись результата в журнал."""
    try:
        affected = operation()
    except (OSError, ValueError, csv.Error, SQLAlchemyError):
        logger.warning("Background student operation failed")
    else:
        logger.info("Background student operation affected %s rows", affected)


@router.post("/import", status_code=202)
def import_csv(
    payload: CsvImport,
    background_tasks: BackgroundTasks,
    repository: Repository,
    settings: Configuration,
) -> dict[str, str]:
    """Запланировать импорт."""
    csv_path = settings.csv_import_root / payload.path
    try:
        csv_path = csv_path.resolve(strict=True)
        valid_path = (
            csv_path.is_relative_to(settings.csv_import_root)
            and csv_path.suffix.lower() == ".csv"
            and csv_path.is_file()
        )
    except (OSError, ValueError, RuntimeError):
        valid_path = False
    if not valid_path:
        raise HTTPException(status_code=422, detail="Invalid path")
    background_tasks.add_task(
        run_background, partial(repository.load_csv, csv_path)
    )
    return {"message": "Import scheduled"}


@router.post("/bulk-delete", status_code=202)
def bulk_delete(
    payload: StudentBatchDelete,
    background_tasks: BackgroundTasks,
    repository: Repository,
) -> dict[str, str]:
    """Запланировать удаление."""
    background_tasks.add_task(
        run_background,
        partial(repository.delete_students, payload.ids),
    )
    return {"message": "Deletion scheduled"}
