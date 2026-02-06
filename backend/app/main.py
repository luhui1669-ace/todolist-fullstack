from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import connect, init_db, resolve_db_path
from .routers.todos import router as todos_router


def create_app(*, db_path: str | None = None) -> FastAPI:
    resolved = resolve_db_path(db_path)
    init_db(resolved)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Keep a single connection for this process (simple todo app).
        conn = connect(resolved)
        app.state.conn = conn
        try:
            yield
        finally:
            conn.close()

    app = FastAPI(title="TodoList API", version="1.0.0", lifespan=lifespan)

    # Dev-friendly CORS; narrow in production.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://localhost:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(todos_router, prefix="/api")

    @app.get("/health")
    def health():
        return {"ok": True}

    return app


app = create_app()

