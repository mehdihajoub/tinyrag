CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS documents (
    id        SERIAL PRIMARY KEY,
    name      TEXT NOT NULL,
    content   TEXT NOT NULL,
    embedding vector(384)
);