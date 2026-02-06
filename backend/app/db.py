from __future__ import annotations

import os
import sqlite3
from pathlib import Path


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS todos (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  title      TEXT    NOT NULL CHECK (length(trim(title)) > 0 AND length(title) <= 200),
  completed  INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
  created_at TEXT    NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_todos_completed_created_at
ON todos (completed, created_at DESC);
""".strip()


def resolve_db_path(explicit_db_path: str | None = None) -> str:
    """
    Resolve DB path in order:
    1) explicit_db_path (function argument)
    2) env TODO_DB_PATH
    3) default: ./todos.db (current working directory)
    """
    if explicit_db_path:
        return explicit_db_path
    env_path = os.environ.get("TODO_DB_PATH")
    if env_path:
        return env_path
    return "todos.db"


def ensure_parent_dir(db_path: str) -> None:
    p = Path(db_path)
    if p.parent and str(p.parent) != ".":
        p.parent.mkdir(parents=True, exist_ok=True)


def connect(db_path: str) -> sqlite3.Connection:
    ensure_parent_dir(db_path)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    finally:
        conn.close()
