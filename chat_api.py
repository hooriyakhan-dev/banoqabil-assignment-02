"""
FastAPI backend for the React chatbot UI.
Reuses everything from banoqabil_rag.py (the terminal script stays untouched).

Run:  uvicorn chat_api:app --port 8000
"""

import csv
import json
import os
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai.chat_models import ChatOpenAI
from langchain_pinecone import PineconeVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pinecone import Pinecone
from pydantic import BaseModel

import banoqabil_rag as rag

LOG_FILE = "hallucination_log.csv"
state = {}


def build_pipeline():
    load_dotenv()
    llm_key = os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")
    missing = [
        n for n, v in [
            ("OPENAI_API_KEY", llm_key),
            ("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY")),
            ("PINECONE_API_KEY", os.getenv("PINECONE_API_KEY")),
        ] if not v
    ]
    if missing:
        raise RuntimeError("Missing in .env: " + ", ".join(missing))

    json_paths = rag.resolve_json_paths([rag.DEFAULT_JSON])
    if not json_paths:
        raise RuntimeError(f"{rag.DEFAULT_JSON} not found next to chat_api.py")

    documents = rag.load_json_files(json_paths)
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=rag.CHUNK_SIZE, chunk_overlap=rag.CHUNK_OVERLAP
    ).split_documents(documents)

    embeddings = rag.PlainListEmbeddings(model=rag.EMBEDDING_MODEL)
    dimension = len(embeddings.embed_query("dimension probe"))
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = rag.ensure_index(pc, dimension)

    namespace = f"web-{rag.fingerprint(json_paths)}"
    vectorstore = PineconeVectorStore(index=index, embedding=embeddings, namespace=namespace)
    if rag.namespace_vector_count(index, namespace) < len(chunks):
        ids = [f"{namespace}-{i}" for i in range(len(chunks))]
        rag.upload_chunks(vectorstore, chunks, ids)
        rag.wait_until_searchable(index, namespace, len(chunks))

    model = ChatOpenAI(
        openai_api_key=llm_key, model=rag.LLM_MODEL, base_url=rag.LLM_BASE_URL, temperature=0
    )
    prompt = ChatPromptTemplate.from_template(rag.PROMPT_TEMPLATE)
    state["chain"] = prompt | model | StrOutputParser()
    state["retriever"] = vectorstore.as_retriever(search_kwargs={"k": rag.TOP_K})


@asynccontextmanager
async def lifespan(app):
    build_pipeline()
    print("Chat UI backend ready.")
    yield


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
   allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://banoqabil-assistant-ui.vercel.app",
],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


class LogRequest(BaseModel):
    question: str
    answer: str
    sources: list = []


@app.post("/api/chat")
def chat(req: ChatRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(400, "Empty question")

    def stream():
        try:
            docs = state["retriever"].invoke(question)
            answer = ""
            for piece in state["chain"].stream(
                {"context": rag.format_docs(docs), "question": question}
            ):
                answer += piece
                yield json.dumps({"token": piece}) + "\n"

            sources, seen = [], set()
            if docs and not answer.strip().lower().startswith("i don't know"):
                for d in docs:
                    url = d.metadata.get("source")
                    if url in seen:
                        continue
                    seen.add(url)
                    sources.append({"title": d.metadata.get("title") or "Page", "url": url})
            yield json.dumps({"sources": sources}) + "\n"
        except Exception as exc:
            yield json.dumps({"error": f"{type(exc).__name__}: {exc}"}) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson")


@app.post("/api/log")
def log_wrong(req: LogRequest):
    new_file = not Path(LOG_FILE).exists()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["time", "question", "answer", "sources"])
        w.writerow([
            datetime.now().isoformat(timespec="seconds"),
            req.question,
            req.answer,
            "; ".join(s.get("url", "") for s in req.sources),
        ])
    return {"ok": True}