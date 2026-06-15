from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import datetime
from fastapi.middleware.cors import CORSMiddleware
from rag.pipeline import mock_rag_query, ingest_document

app = FastAPI(title="Mark42 DevOps Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryReq(BaseModel):
    question: str
    context_type: str = "general"

class DocReq(BaseModel):
    title: str
    content: str

docs = []

@app.get("/health")
def health():
    return {"status": "healthy", "environment": os.getenv("NODE_ENV", "dev")}

@app.post("/api/query")
def query(payload: QueryReq):
    # Mock RAG response since Ollama/ChromaDB might not be running in demo
    ans = mock_rag_query(payload.question, payload.context_type)
    return {"answer": ans, "sources": ["mock_source_1", "mock_source_2"]}

@app.post("/api/ingest")
def ingest(payload: DocReq):
    doc = {"id": str(len(docs)+1), "title": payload.title, "length": len(payload.content)}
    docs.append(doc)
    ingest_document(payload.title, payload.content)
    return doc

@app.get("/api/documents")
def get_docs():
    return {"documents": docs}

@app.delete("/api/documents/{doc_id}")
def delete_doc(doc_id: str):
    global docs
    docs = [d for d in docs if d["id"] != doc_id]
    return {"status": "deleted"}

@app.get("/api/models")
def get_models():
    return {"models": ["llama3.2", "llama3.1", "mistral"]}
