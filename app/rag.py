import os
from sentence_transformers import SentenceTransformer
import psycopg
from pgvector.psycopg import register_vector

DB_URL = os.environ["DATABASE_URL"]
_model = SentenceTransformer("all-MiniLM-L6-v2")  # local, free, 384-dimensional

def connect():
    conn = psycopg.connect(DB_URL)
    register_vector(conn)          # teaches psycopg how to send/receive vectors
    return conn

def embed(text: str):
    return _model.encode(text)     # turns text into a 384-number vector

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