"""Интерфейс кеша."""

from typing import Protocol


class ResponseCache(Protocol):
    """Ответ кеша."""

    def get(
        self,
        key: str,
    ) -> bytes | None:
        """Прочитать ответ."""
        ...

    def set(
        self,
        key: str,
        value: bytes,
    ) -> None:
        """Сохранить ответ."""
        ...
