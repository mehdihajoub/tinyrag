import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from .rag import index_docs, retrieve

app = FastAPI()
# OpenRouter speaks the OpenAI API format, so we use the OpenAI SDK but point
# its base_url at OpenRouter. Same library, different endpoint + key.
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)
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
    resp = client.chat.completions.create(          # 2. generate (OpenAI-format call)
        model="anthropic/claude-haiku-4.5",          # OpenRouter model slug — see openrouter.ai/models
        max_tokens=300,
        messages=[{"role": "user",
                   "content": f"Using only this context:\n{context}\n\nAnswer: {QUESTION}"}],
    )
    return {"question": QUESTION, "answer": resp.choices[0].message.content}

app.mount("/", StaticFiles(directory="app/static", html=True), name="static")