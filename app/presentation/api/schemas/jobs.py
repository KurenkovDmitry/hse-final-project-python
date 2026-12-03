"""Контракты."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.core.settings import MAX_STUDENT_ID


class CsvImport(BaseModel):
    """CsvImport."""

    model_config = ConfigDict(extra="forbid")

    path: str = Field(min_length=1, pattern=r"^[^\x00]+$")


class StudentBatchDelete(BaseModel):
    """StudentBatchDelete."""

    model_config = ConfigDict(extra="forbid")

    ids: list[Annotated[int, Field(ge=1, le=MAX_STUDENT_ID, strict=True)]] = (
        Field(min_length=1)
    )
