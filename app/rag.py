import os
from sentence_transformers import SentenceTransformer
import psycopg
from pgvector.psycopg import register_vector

# .get() returns None if unset, so importing this file never crashes.
# The real value is needed only when we actually connect (in connect()).
DB_URL = os.environ.get("DATABASE_URL")

# Lazy: load the embedding model on first use, not at import.
_model = None
def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")  # local, free, 384-dim
    return _model

def connect():
    conn = psycopg.connect(DB_URL)
    register_vector(conn)          # teaches psycopg how to send/receive vectors
    return conn

def embed(text: str):
    return _get_model().encode(text)   # turns text into a 384-number vector

def index_docs(folder="docs"):
    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM documents")
        if cur.fetchone()[0] > 0:
            return                 # already indexed; don't repeat
        for name in os.listdir(folder):
            text = open(os.path.join(folder, name)).read().strip()
            cur.execute(
                "INSERT INTO documents (name, content, embedding) VALUES (%s, %s, %s)",
                (name, text, embed(text)),
            )
        conn.commit()

def retrieve(query: str, k: int = 1):
    vec = embed(query)
    with connect() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT content FROM documents ORDER BY embedding <-> %s LIMIT %s",
            (vec, k),
        )
        return [row[0] for row in cur.fetchall()]