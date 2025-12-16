# app/routes/user.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional

from ..core.memory import get_user, get_chat_history
from ..core.auth import verify_supabase_token
from ..schemas import ChatItem, HistoryResponse

router = APIRouter(prefix="/user", tags=["user"])

# ---------- Routes ----------

@router.get("/{user_id}")
async def get_user_details(user_id: str):
    """
    (Optional) Get user details by user_id.
    You can later protect this with auth if needed.
    """
    return get_user(user_id)

@router.get(
    "/history",
    response_model=HistoryResponse,
    summary="Get my chat history",
)
async def get_my_history(
    user_id: str = Depends(verify_supabase_token),
):
    """
    Return chat history for the logged-in Supabase user.
    user_id is extracted from JWT token.
    """
    history_rows = get_chat_history(user_id)

    items = [
        ChatItem(
            message=row.get("message"),
            response=row.get("response"),
            created_at=str(row.get("created_at")) if row.get("created_at") else None,
        )
        for row in history_rows
    ]

    return HistoryResponse(user_id=user_id, history=items)
