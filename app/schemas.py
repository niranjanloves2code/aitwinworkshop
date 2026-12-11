from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, description="Recruiter's question for the AI Twin")
    recruiter_name: str = Field(default="Recruiter", description="Name of the recruiter")

class ChatResponse(BaseModel):
    answer: str
    retrieved_chunks: int = 0
    logged_to_db: bool = False
    status: str = "success"