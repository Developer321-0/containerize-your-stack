"""
TaskRepository defines the storage contract. TaskService and the routes are
built only against this interface. InMemoryTaskRepository is the original
"A2" storage; PostgresTaskRepository (see postgres_repository.py) implements
the exact same methods so it can be swapped in with zero changes anywhere
else in the codebase.
"""

import itertools
import threading
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Optional


class TaskRepository(ABC):
    @abstractmethod
    def create(self, title: str) -> dict:
        ...

    @abstractmethod
    def list_all(self) -> list[dict]:
        ...

    @abstractmethod
    def get(self, task_id: int) -> Optional[dict]:
        ...

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        ...


class InMemoryTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._tasks: dict[int, dict] = {}
        self._ids = itertools.count(1)

    def create(self, title: str) -> dict:
        with self._lock:
            task_id = next(self._ids)
            task = {
                "id": task_id,
                "title": title,
                "done": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._tasks[task_id] = task
            return task

    def list_all(self) -> list[dict]:
        with self._lock:
            return sorted(self._tasks.values(), key=lambda t: t["id"])

    def get(self, task_id: int) -> Optional[dict]:
        with self._lock:
            return self._tasks.get(task_id)

    def delete(self, task_id: int) -> bool:
        with self._lock:
            return self._tasks.pop(task_id, None) is not None
