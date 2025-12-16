from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# ==========================================
# AUTH SCHEMAS
# ==========================================

class LoginRequest(BaseModel):
    email: str = Field(..., description="User email address")
    password: str = Field(..., description="User password")

class LoginResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    user_id: str = Field(..., description="User ID from Supabase")
    email: str = Field(..., description="User email")

class SignupRequest(BaseModel):
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password (minimum 6 characters)")

class SignupResponse(BaseModel):
    user_id: str = Field(..., description="Created user ID")
    email: str = Field(..., description="User email")
    message: str = Field(..., description="Success message")

# ==========================================
# CHAT SCHEMAS
# ==========================================

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000, description="User message to the RAG agent")

class ChatResponse(BaseModel):
    response: str = Field(..., description="Generated response from the RAG agent")
    log: Dict[str, Any] = Field(..., description="Logging metadata")

# ==========================================
# INGEST SCHEMAS
# ==========================================

class IngestResponse(BaseModel):
    status: str = Field(..., description="Ingestion status")
    message: Optional[str] = Field(None, description="Additional information")

# ==========================================
# USER/HISTORY SCHEMAS
# ==========================================

class ChatItem(BaseModel):
    message: Optional[str] = Field(None, description="User message")
    response: Optional[str] = Field(None, description="Agent response")
    created_at: Optional[str] = Field(None, description="Timestamp of the chat")

class HistoryResponse(BaseModel):
    user_id: str = Field(..., description="User ID")
    history: List[ChatItem] = Field(..., description="List of chat history items")

# ==========================================
# HEALTH CHECK SCHEMAS
# ==========================================

class HealthResponse(BaseModel):
    status: str = Field(..., description="Service status")
    timestamp: Optional[str] = Field(None, description="Health check timestamp")

# ==========================================
# ERROR SCHEMAS
# ==========================================

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
