# app/routes/auth.py
from fastapi import APIRouter
from ..core.auth import (
    LoginRequest,
    LoginResponse,
    SignupRequest,
    SignupResponse,
    supabase_login,
    supabase_signup,
)

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=SignupResponse, summary="Create a new user")
async def signup(body: SignupRequest):
    """
    Sign up a new user in Supabase Auth using email + password.
    """
    return supabase_signup(body.email, body.password)

@router.post("/login", response_model=LoginResponse, summary="Login existing user")
async def login(body: LoginRequest):
    """
    Login user via Supabase Auth and return JWT access token.
    """
    return supabase_login(body.email, body.password)
