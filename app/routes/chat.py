# app/routes/chat.py

from fastapi import APIRouter, HTTPException, Depends , Security
from pydantic import BaseModel
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


from ..core.vectorstore import get_vectorstore
from ..core.prompt_builder import build_prompt
from ..core.memory import get_chat_history, log_chat
from app.core.auth import verify_supabase_token
import google.generativeai as genai

router = APIRouter(
    prefix="/chat",
    tags=["chat"],
)

class ChatBody(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    log: dict

@router.post(
    "",
    response_model=ChatResponse,
    summary="Chat with the RAG agent",
       
)
async def chat(
    body: ChatBody,
    user_id: str = Depends(verify_supabase_token),   # still needed
):
    message = body.message

    # 1. Vector search
    vectordb = get_vectorstore()
    docs = vectordb.similarity_search(message, k=5 , filter={"user_id": user_id})

    # 2. Chat history
    history_rows = get_chat_history(user_id, limit=5)
    chat_lines = [row["message"] for row in history_rows[::-1]]

    # 3. Prompt
    prompt = build_prompt(message, docs, chat_lines)

    # 4. OpenAI LLM call
    # llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    model = genai.GenerativeModel("gemini-2.5-flash")
    # resp = llm.invoke(prompt)
    resp = model.generate_content(prompt)
    text = resp.text

    # 5. Log both to Supabase + Mongo
    metadata = {"retrieved_docs": len(docs)}
    log_results = log_chat(user_id, message, text, metadata=metadata)

    return ChatResponse(response=text, log=log_results)


@router.get("/health")
async def health_check():
    """Check if chat route is operational."""
    return {"status": "ok"}
