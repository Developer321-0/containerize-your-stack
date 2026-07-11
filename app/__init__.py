import os

from flask import Flask

from app.repository import InMemoryTaskRepository
from app.service import TaskService
from app.routes import bp as tasks_bp


def create_app() -> Flask:
    app = Flask(__name__)

    # REPO_TYPE decides which repository implementation backs the service.
    # This is the whole point of the assignment: the service and routes
    # below are built against the TaskRepository interface and never
    # change no matter which concrete repository is selected here.
    repo_type = os.getenv("REPO_TYPE", "postgres").lower()

    if repo_type == "memory":
        repository = InMemoryTaskRepository()
    elif repo_type == "postgres":
        # Imported lazily so memory mode never needs psycopg2 installed.
        from app.postgres_repository import PostgresTaskRepository

        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            raise RuntimeError("DATABASE_URL must be set when REPO_TYPE=postgres")
        repository = PostgresTaskRepository(database_url)
    else:
        raise RuntimeError(f"Unknown REPO_TYPE: {repo_type}")

    service = TaskService(repository)

    app.config["task_service"] = service
    app.register_blueprint(tasks_bp)

    @app.get("/health")
    def health():
        return {"status": "ok", "repo": repo_type}

    @app.get("/health/redis")
    def health_redis():
        # Stretch goal: prove Redis is reachable from the app container.
        import redis

        redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
        try:
            client = redis.from_url(redis_url, socket_connect_timeout=2)
            pong = client.ping()
            return {"status": "ok", "ping": pong}
        except Exception as e:
            return {"status": "error", "detail": str(e)}, 503

    return app
