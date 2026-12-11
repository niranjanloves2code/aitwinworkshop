from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import ChatRequest, ChatResponse
from app.ragservice import ingest_resume, retrieve_context
from app.llmservice import get_twin_response
from app.dbservice import init_db, log_interaction, get_recent_logs

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Initialize PostgreSQL table
    init_db()
    # 2. Auto-index PDF resume into ChromaDB
    try:
        count = ingest_resume("data/resume.pdf")
        print(f"ChromaDB: Indexed {count} resume chunks.")
    except Exception as e:
        print(f"Startup ingest skipped: {e}")
    yield

app = FastAPI(
    title="AI Twin API",
    description="Personal AI Twin with RAG (ChromaDB), Structured Logs (PostgreSQL), and Agentic Tools",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "AI Twin Backend"}

@app.post("/api/v1/ingest")
def ingest_document():
    try:
        count = ingest_resume("data/resume.pdf")
        return {"status": "success", "message": f"Indexed {count} chunks from resume."}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/api/v1/chat", response_model=ChatResponse)
def chat_with_twin(payload: ChatRequest):
    chunks = retrieve_context(payload.question, top_k=3)
    reply = get_twin_response(
        question=payload.question,
        context_chunks=chunks,
        recruiter_name=payload.recruiter_name
    )
    logged = log_interaction(payload.recruiter_name, payload.question, reply)
    return ChatResponse(
        answer=reply,
        retrieved_chunks=len(chunks),
        logged_to_db=logged
    )

@app.get("/api/v1/logs")
def fetch_chat_logs(limit: int = 10):
    """View structured recruiter Q&A logs stored in PostgreSQL."""
    return {"logs": get_recent_logs(limit=limit)}