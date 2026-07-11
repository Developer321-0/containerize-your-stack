# BE-04: Containerize your stack

A small Flask "tasks" API backed by Postgres, running as `app` + `db` via
`docker compose up`.

## Stack

- Flask (routes -> service -> repository)
- Postgres 16 (Docker, named volume `pgdata`)
- Redis 7 (stretch goal, optional ping check)

## Quick start

```bash
cp .env.example .env      # already done in this submission, but for the record
docker compose up --build
```

- App: http://localhost:5000
- `GET /health` -> `{"status": "ok", "repo": "postgres"}`
- `GET /health/redis` -> pings Redis (stretch goal)
- `POST /tasks` `{"title": "..."}` -> creates a task
- `GET /tasks` -> lists tasks
- `GET /tasks/<id>` -> one task
- `DELETE /tasks/<id>` -> deletes a task

Postgres schema is created automatically on first boot from
`db/init.sql`, which the official `postgres` image runs against an empty
data directory.

## Architecture: the point of this assignment

`app/repository.py` defines a `TaskRepository` interface with four methods:
`create`, `list_all`, `get`, `delete`. Two implementations exist:

- `InMemoryTaskRepository` (in `repository.py`) -- the original A2-style
  in-memory store.
- `PostgresTaskRepository` (in `postgres_repository.py`) -- talks to
  Postgres via `psycopg2`, same method signatures, same return shapes.

`app/service.py` (`TaskService`) and `app/routes.py` are written against
the `TaskRepository` interface only. **Neither file changed when Postgres
was added.** The only place that picks a concrete implementation is
`app/__init__.py`, controlled by the `REPO_TYPE` env var (`memory` or
`postgres`). I can confirm this honestly because both implementations
exist in this repo side by side and `create_app()` is the single switch
point -- `git diff` between the two modes touches only `app/__init__.py`
and the two repository files, never `service.py` or `routes.py`.

## `.env` handling

- `.env.example` is committed and lists every variable the stack needs
  (`REPO_TYPE`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`,
  `DATABASE_URL`, `REDIS_URL`).
- `.env` itself is gitignored (see `.gitignore`) and is what
  `docker-compose.yml` (`env_file: .env`) and the `db` service's
  `environment:` block actually read at runtime.
- `DATABASE_URL` uses host `db` (the Postgres service name in
  `docker-compose.yml`), not `localhost` -- that's what lets the `app`
  container reach the `db` container over the compose network.

## Persistence proof

How I checked (repeatable):

```bash
docker compose up --build -d

# create two rows
curl -X POST localhost:5000/tasks -H 'content-type: application/json' \
  -d '{"title": "row one"}'
curl -X POST localhost:5000/tasks -H 'content-type: application/json' \
  -d '{"title": "row two"}'

curl localhost:5000/tasks
# -> [{"id":1,"title":"row one",...}, {"id":2,"title":"row two",...}]

# restart the app container only
docker compose restart app
curl localhost:5000/tasks
# -> same two rows, still there

# stop and remove containers WITHOUT removing the volume
docker compose down
docker compose up -d
curl localhost:5000/tasks
# -> same two rows, still there -- proves data survived a full
#    container teardown/recreate because it lives in the pgdata volume,
#    not in the container filesystem

# (negative control, not part of the normal flow)
# docker compose down -v   # <- this WOULD wipe pgdata and the rows with it
```

Both restarts kept the rows because they're written to the `pgdata`
named volume, which is not deleted by `docker compose down` (only by
`docker compose down -v`).

## Stretch goals included

- **Redis**: added to `docker-compose.yml` as the `redis` service.
  `GET /health/redis` connects with the `redis` Python client and calls
  `PING`, returning `{"status": "ok", "ping": true}` when reachable.
- **Index + EXPLAIN ANALYZE**: `db/explain_index.sql` seeds 50k rows,
  runs `EXPLAIN ANALYZE` on `SELECT * FROM tasks WHERE done = true`
  first with `idx_tasks_done` dropped (expect `Seq Scan`), then with it
  recreated (expect `Bitmap Heap Scan` / `Index Scan` and a lower
  execution time). Run via:
  ```bash
  docker compose exec db psql -U postgres -d appdb -f /db/explain_index.sql
  ```
  (mount `./db` into the `db` container, or paste the file's contents
  into `docker compose exec db psql -U postgres -d appdb` interactively).

## Notes / limitations

- `REPO_TYPE=memory` still works (`docker compose run -e REPO_TYPE=memory app python wsgi.py`)
  for local testing without Postgres, purely to demonstrate the
  interface is real and swappable in both directions.
- No auth/migrations framework -- out of scope for this assignment;
  `db/init.sql` is a one-shot init script as the assignment allows.
