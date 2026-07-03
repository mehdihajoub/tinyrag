import os
import sys
import logging
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from .rag import index_docs, retrieve

# Structured (JSON) logs to stdout, so a log system can parse and search them.
logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format='{"level":"%(levelname)s","msg":"%(message)s"}',
)

app = FastAPI()
QUESTION = "What is TinyRAG and why is it built?"

# Lazy: build the client only when /ask is called, not at import time.
# This lets the app be imported (and /health tested) with no API key present.
def get_client():
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ["OPENROUTER_API_KEY"],
    )

@app.on_event("startup")
def startup():
    try:
        index_docs()
    except Exception as e:
        logging.warning(f"skipping indexing: {e}")

@app.get("/health")
def health():
    return {"status": "ok"} 

@app.post("/ask")
def ask():
    logging.info("answering question")
    context = "\n".join(retrieve(QUESTION))         # 1. retrieve
    resp = get_client().chat.completions.create(    # 2. generate (OpenAI-format call)
        model="anthropic/claude-haiku-4.5",          # OpenRouter model slug — see openrouter.ai/models
        max_tokens=300,
        messages=[{"role": "user",
                   "content": f"Using only this context:\n{context}\n\nAnswer: {QUESTION}"}],
    )
    return {"question": QUESTION, "answer": resp.choices[0].message.content}

app.mount("/", StaticFiles(directory="app/static", html=True), name="static")