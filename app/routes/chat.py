# app/routes/chat.py

from fastapi import APIRouter, HTTPException, Depends, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.rag_graph import create_rag_graph
from app.core.memory import log_chat
from app.core.auth import verify_supabase_token
from app.schemas import ChatRequest, ChatResponse
import os
router = APIRouter(
    prefix="/chat",
    tags=["chat"],
)

# Initialize the RAG graph 
rag_graph = create_rag_graph()

@router.post(
    "",
    response_model=ChatResponse,
    summary="Chat with the RAG agent using LangGraph workflow",
)
async def chat(
    body: ChatRequest,
    user_id: str = Depends(verify_supabase_token),
):
    message = body.message
    
    # Prepare initial state for LangGraph
    initial_state = {
        "question": message,
        "user_id": user_id,
        "documents": [],
        "chat_history": [],
        "generation": "",
        "metadata": {},
        "retrieved_docs_count": 0
    }
    
    try:
        # LangGraph workflow
        result = rag_graph.invoke(initial_state)
        
        # Log using existing memory module
        log_results = log_chat(
            user_id, 
            message, 
            result["generation"], 
            metadata=result["metadata"]
        )
        
        return ChatResponse(
            response=result["generation"], 
            log=log_results
        )
    
    except Exception as e:
        # Error handling with fallback
        raise HTTPException(
            status_code=500, 
            detail=f"RAG workflow error: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """Check if chat route is operational."""
    return {"status": "ok"}
