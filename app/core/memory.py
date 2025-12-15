from supabase import create_client, Client
from typing import Optional, List, Dict, Any, cast
import logging
from app.config import SUPABASE_URL, SUPABASE_KEY, SUPABASE_SERVICE_ROLE_KEY

logger = logging.getLogger("rag.memory")
logger.setLevel(logging.INFO)

# --- Supabase setup ---
# Prefer Service Role Key for backend operations to bypass RLS
_key_to_use = SUPABASE_SERVICE_ROLE_KEY if SUPABASE_SERVICE_ROLE_KEY else SUPABASE_KEY

if SUPABASE_URL is not None:
    if _key_to_use:
        _supabase: Client = create_client(SUPABASE_URL, _key_to_use)
    else:
        logger.error("No Supabase key found (neither SERVICE_ROLE_KEY nor KEY)")
        raise ValueError("Supabase keys are missing")
elif SUPABASE_URL is None:
    # Handle the case when SUPABASE_URL is None
    logger.error("SUPABASE_URL is None")
    raise ValueError("SUPABASE_URL is None")

# --- Helper functions ---
def get_user(user_id: str) -> Optional[dict]:
    """
    Get user details.
    Formerly fetched from MongoDB 'users' collection.
    Now deprecated/placeholder as user management is handled by Supabase Auth.
    """
    # If you implement a 'profiles' table in Supabase, fetch it here.
    return None

def upsert_user(user_doc: dict):
    """
    Deprecated: Insert or update user profile.
    Formerly wrote to MongoDB 'users' collection.
    """
    pass

def get_chat_history(user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Read from Supabase chat_history table (latest first)"""
    try:
        res = _supabase.table("chat_history").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(limit).execute()
        # Postgrest raises exceptions on error, so if we are here, it succeeded.
        return cast(List[Dict[str, Any]], res.data)
    except Exception as e:
        logger.exception("Failed to read history from Supabase: %s", e)
        return []

def save_chat_supabase(user_id: str, message: str, response: str, metadata: Optional[dict] = None):
    """Persist chat to Supabase chat_history table"""
    try:
        payload = {
            "user_id": user_id, 
            "message": message, 
            "response": response,
            "metadata": metadata or {}
        }
        _supabase.table("chat_history").insert(payload).execute()
        return True
    except Exception as e:
        logger.exception("Supabase insert exception: %s", e)
        return False

def log_chat(user_id: str, message: str, response: str, metadata: Optional[dict] = None):
    """
    Write to Supabase.
    """
    results = {"supabase": False}

    # write to Supabase
    try:
        results["supabase"] = save_chat_supabase(user_id, message, response, metadata)
    except Exception as e:
        logger.exception("Exception saving to Supabase: %s", e)
        results["supabase"] = False

    return results
