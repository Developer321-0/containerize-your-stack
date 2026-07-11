-- Stretch goal: seed a bunch of rows, then compare EXPLAIN ANALYZE
-- on a query filtering by `done` with the index dropped vs. present.
-- Run with: docker compose exec db psql -U $POSTGRES_USER -d $POSTGRES_DB -f /db/explain_index.sql
-- (mount ./db into the db container, or paste piece by piece into psql)

-- 1. Seed ~50k rows
INSERT INTO tasks (title, done)
SELECT 'seed task ' || g, (g % 10 = 0)
FROM generate_series(1, 50000) AS g;

-- 2. WITHOUT the index
DROP INDEX IF EXISTS idx_tasks_done;
EXPLAIN ANALYZE SELECT * FROM tasks WHERE done = true;

-- 3. WITH the index
CREATE INDEX IF NOT EXISTS idx_tasks_done ON tasks (done);
EXPLAIN ANALYZE SELECT * FROM tasks WHERE done = true;
