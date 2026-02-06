from __future__ import annotations

import sqlite3
from typing import Iterable


def list_todos(conn: sqlite3.Connection, *, filter_value: str) -> list[sqlite3.Row]:
    if filter_value == "active":
        where = "WHERE completed = 0"
        params: Iterable[object] = ()
    elif filter_value == "completed":
        where = "WHERE completed = 1"
        params = ()
    else:
        where = ""
        params = ()

    cur = conn.execute(
        f"""
        SELECT id, title, completed, created_at, updated_at
        FROM todos
        {where}
        ORDER BY created_at DESC, id DESC
        """,
        tuple(params),
    )
    return list(cur.fetchall())


def create_todo(conn: sqlite3.Connection, *, title: str) -> sqlite3.Row:
    cur = conn.execute(
        """
        INSERT INTO todos (title, completed, created_at, updated_at)
        VALUES (trim(?), 0, datetime('now'), datetime('now'))
        """,
        (title,),
    )
    todo_id = cur.lastrowid
    conn.commit()
    return get_todo(conn, todo_id)


def get_todo(conn: sqlite3.Connection, todo_id: int) -> sqlite3.Row:
    cur = conn.execute(
        """
        SELECT id, title, completed, created_at, updated_at
        FROM todos
        WHERE id = ?
        """,
        (todo_id,),
    )
    row = cur.fetchone()
    if row is None:
        raise KeyError("todo_not_found")
    return row


def patch_todo_completed(conn: sqlite3.Connection, *, todo_id: int, completed: bool) -> sqlite3.Row:
    conn.execute(
        """
        UPDATE todos
        SET completed = ?, updated_at = datetime('now')
        WHERE id = ?
        """,
        (1 if completed else 0, todo_id),
    )
    if conn.total_changes == 0:
        raise KeyError("todo_not_found")
    conn.commit()
    return get_todo(conn, todo_id)


def delete_todo(conn: sqlite3.Connection, todo_id: int) -> None:
    conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    if conn.total_changes == 0:
        raise KeyError("todo_not_found")
    conn.commit()


def delete_many(conn: sqlite3.Connection, *, mode: str) -> int:
    if mode == "completed":
        cur = conn.execute("DELETE FROM todos WHERE completed = 1")
    elif mode == "all":
        cur = conn.execute("DELETE FROM todos")
    else:
        raise ValueError("invalid_mode")

    deleted = cur.rowcount if cur.rowcount is not None else 0
    conn.commit()
    return int(deleted)

