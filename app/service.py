from typing import Optional

from app.repository import TaskRepository


class TaskService:
    """Business logic layer. Depends only on the TaskRepository interface,
    so it never needs to know or care whether it's talking to memory or
    Postgres."""

    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def create_task(self, title: str) -> dict:
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")
        return self._repository.create(title)

    def list_tasks(self) -> list[dict]:
        return self._repository.list_all()

    def get_task(self, task_id: int) -> Optional[dict]:
        return self._repository.get(task_id)

    def delete_task(self, task_id: int) -> bool:
        return self._repository.delete(task_id)
