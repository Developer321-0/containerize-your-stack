"""
Postgres-backed implementation of TaskRepository. Same method signatures,
same return shapes as InMemoryTaskRepository -- that's what lets app/__init__.py
swap it in without touching TaskService or the routes.
"""

from typing import Optional

import psycopg2
import psycopg2.extras

from app.repository import TaskRepository


class PostgresTaskRepository(TaskRepository):
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    def _connect(self):
        return psycopg2.connect(self._database_url)

    def create(self, title: str) -> dict:
        with self._connect() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    INSERT INTO tasks (title, done)
                    VALUES (%s, false)
                    RETURNING id, title, done, created_at
                    """,
                    (title,),
                )
                row = cur.fetchone()
                conn.commit()
                return _serialize(row)

    def list_all(self) -> list[dict]:
        with self._connect() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    "SELECT id, title, done, created_at FROM tasks ORDER BY id"
                )
                rows = cur.fetchall()
                return [_serialize(r) for r in rows]

    def get(self, task_id: int) -> Optional[dict]:
        with self._connect() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    "SELECT id, title, done, created_at FROM tasks WHERE id = %s",
                    (task_id,),
                )
                row = cur.fetchone()
                return _serialize(row) if row else None

    def delete(self, task_id: int) -> bool:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
                deleted = cur.rowcount > 0
                conn.commit()
                return deleted


def _serialize(row: dict) -> dict:
    row = dict(row)
    if row.get("created_at") is not None:
        row["created_at"] = row["created_at"].isoformat()
    return row
