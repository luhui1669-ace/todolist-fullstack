from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


FilterValue = Literal["all", "active", "completed"]
DeleteMode = Literal["completed", "all"]


def _sqlite_dt_to_iso_z(value: str) -> str:
    """
    SQLite datetime('now') -> "YYYY-MM-DD HH:MM:SS"
    Convert to ISO string with Z suffix: "YYYY-MM-DDTHH:MM:SSZ"
    """
    # tolerate already-iso inputs
    if "T" in value and value.endswith("Z"):
        return value
    dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return dt.isoformat().replace("+00:00", "Z")


class TodoOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    title: str
    completed: bool
    created_at: str = Field(alias="createdAt")
    updated_at: str = Field(alias="updatedAt")

    @staticmethod
    def from_row(row) -> "TodoOut":
        return TodoOut(
            id=int(row["id"]),
            title=str(row["title"]),
            completed=bool(row["completed"]),
            createdAt=_sqlite_dt_to_iso_z(str(row["created_at"])),
            updatedAt=_sqlite_dt_to_iso_z(str(row["updated_at"])),
        )


class TodoListOut(BaseModel):
    items: list[TodoOut]


class TodoCreateIn(BaseModel):
    title: str


class TodoPatchIn(BaseModel):
    completed: bool


class DeleteResult(BaseModel):
    deleted: int

