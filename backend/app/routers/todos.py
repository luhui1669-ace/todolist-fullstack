from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from starlette.requests import Request

from ..models import (
    DeleteResult,
    DeleteMode,
    FilterValue,
    TodoCreateIn,
    TodoListOut,
    TodoOut,
    TodoPatchIn,
)
from ..repo import create_todo, delete_many, delete_todo, list_todos, patch_todo_completed


router = APIRouter(prefix="/todos", tags=["todos"])


def get_conn(request: Request):
    return request.app.state.conn


@router.get("", response_model=TodoListOut)
def api_list_todos(
    filter: FilterValue = Query(default="all"),  # noqa: A002 (shadow built-in)
    conn=Depends(get_conn),
):
    rows = list_todos(conn, filter_value=filter)
    return TodoListOut(items=[TodoOut.from_row(r) for r in rows])


@router.post("", status_code=201, response_model=TodoOut)
def api_create_todo(payload: TodoCreateIn, conn=Depends(get_conn)):
    title = (payload.title or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="title_empty")
    if len(title) > 200:
        raise HTTPException(status_code=400, detail="title_too_long")

    row = create_todo(conn, title=title)
    return TodoOut.from_row(row)


@router.patch("/{todo_id}", response_model=TodoOut)
def api_patch_todo(todo_id: int, payload: TodoPatchIn, conn=Depends(get_conn)):
    try:
        row = patch_todo_completed(conn, todo_id=todo_id, completed=payload.completed)
    except KeyError:
        raise HTTPException(status_code=404, detail="todo_not_found")
    return TodoOut.from_row(row)


@router.delete("/{todo_id}", status_code=204)
def api_delete_todo(todo_id: int, conn=Depends(get_conn)):
    try:
        delete_todo(conn, todo_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="todo_not_found")
    return Response(status_code=204)


@router.delete("", response_model=DeleteResult)
def api_delete_many(mode: DeleteMode = Query(...), conn=Depends(get_conn)):
    deleted = delete_many(conn, mode=mode)
    return DeleteResult(deleted=deleted)

