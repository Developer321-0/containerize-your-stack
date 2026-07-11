CREATE TABLE IF NOT EXISTS tasks (
    id          SERIAL PRIMARY KEY,
    title       TEXT NOT NULL,
    done        BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Stretch: index used for the EXPLAIN ANALYZE comparison in the README.
CREATE INDEX IF NOT EXISTS idx_tasks_done ON tasks (done);
