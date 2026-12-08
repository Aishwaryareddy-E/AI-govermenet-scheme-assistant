from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from src.rag.pipeline import RAGPipeline

pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pipeline
    pipeline = RAGPipeline()
    yield


app = FastAPI(title="Government Scheme Assistant", lifespan=lifespan)


class ChatRequest(BaseModel):
    question: str
    conversation_history: list[dict] | None = None


class Source(BaseModel):
    name: str
    url: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    chunks_used: int


@app.get("/health")
def health():
    return {"status": "ok", "pipeline_ready": pipeline is not None}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if pipeline is None:
        return {"answer": "The knowledge base is still starting.", "sources": [], "chunks_used": 0}
    return pipeline.answer(request.question, request.conversation_history)
