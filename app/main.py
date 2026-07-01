import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from anthropic import Anthropic
from .rag import index_docs, retrieve

app = FastAPI()
client = Anthropic(api_key = os.environ['ANTHROPIC_API_KEY'])
QUESTION = "What is TinyRAG and why is it built?"

@app.on_event("startup")
def startup():
    index_docs()

@app.get("/health")
def health():
    return {"status": "ok"} 

@app.post("/ask")
def ask():
    context = "\n".join(retrieve(QUESTION))         # 1. retrieve
    msg = client.messages.create(                   # 2. generate
        model="claude-haiku-4-5-20251001",          # confirm current string at docs.claude.com
        max_tokens=300,
        messages=[{"role": "user",
                   "content": f"Using only this context:\n{context}\n\nAnswer: {QUESTION}"}],
    )
    return {"question": QUESTION, "answer": msg.content[0].text}

app.mount("/", StaticFiles(directory="app/static", html=True), name="static")