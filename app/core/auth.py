# app/core/auth.py

import os
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from supabase import create_client, Client

# ---------------------------
# ENV VARIABLES
# ---------------------------

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_KEY")  # Public anon key
SUPABASE_SERVICE_ROLE = os.getenv("SUPABASE_SERVICE_ROLE_KEY")  # Service key
SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET")

if not SUPABASE_URL:
    raise RuntimeError("SUPABASE_URL ENV variable missing")

if not SUPABASE_ANON_KEY:
    raise RuntimeError("SUPABASE_KEY (anon key) missing")

if not SUPABASE_SERVICE_ROLE:
    raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY missing — token verification will break")

auth_scheme = HTTPBearer()

# ---------------------------
# SUPABASE CLIENTS
# ---------------------------

# Public client for login/signup
supabase_public: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

# Admin client for verifying JWTs
supabase_admin: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE)

# ---------------------------
# Pydantic Models
# ---------------------------

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str

class SignupRequest(BaseModel):
    email: str
    password: str

class SignupResponse(BaseModel):
    user_id: str
    email: str
    message: str

# ---------------------------
# Signup
# ---------------------------

def supabase_signup(email: str, password: str) -> SignupResponse:
    try:
        res = supabase_public.auth.sign_up({"email": email, "password": password})
    except Exception as e:
        raise HTTPException(500, f"Supabase signup error: {e}")

    if not res.user:
        raise HTTPException(400, "Email already exists or invalid")

    return SignupResponse(
        user_id=res.user.id,
        email=res.user.email,
        message="User created. Check your email for confirmation if enabled.",
    )

# ---------------------------
# Login
# ---------------------------

def supabase_login(email: str, password: str) -> LoginResponse:
    try:
        res = supabase_public.auth.sign_in_with_password({"email": email, "password": password})
    except Exception as e:
        raise HTTPException(500, f"Supabase login error: {e}")

    if not res.session or not res.user:
        raise HTTPException(401, "Invalid credentials or email not confirmed")

    return LoginResponse(
        access_token=res.session.access_token,
        user_id=res.user.id,
        email=res.user.email,
    )

# ---------------------------
# Verify JWT Token
# ---------------------------

def verify_supabase_token(credentials: HTTPAuthorizationCredentials = Depends(auth_scheme)) -> str:
    token = credentials.credentials

    print("\n========== TOKEN DEBUG START ==========")
    print("🔹 Raw token received:")
    print(token)

    # Decode header only (no verify)
    import jwt
    try:
        header = jwt.get_unverified_header(token)
        print("🔹 JWT Header:", header)
    except Exception as e:
        print("❌ Could not read JWT header:", e)
        raise HTTPException(401, "Malformed JWT")

    # Decode payload only (no verify)
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        print("🔹 JWT Payload:", payload)
    except Exception as e:
        print("❌ Could not decode JWT payload:", e)
        raise HTTPException(401, "Malformed JWT payload")

    print("🔹 Using SERVICE ROLE key to validate token")

    try:
        user_response = supabase_admin.auth.get_user(token)
        print("🔹 Supabase user_response:", user_response)
    except Exception as e:
        print("❌ supabase_admin.auth.get_user ERROR:", e)
        print("========== TOKEN DEBUG END ==========\n")
        raise HTTPException(401, f"Invalid token: {e}")

    if not user_response or not user_response.user:
        print("❌ No user returned from Supabase")
        print("========== TOKEN DEBUG END ==========\n")
        raise HTTPException(401, "Invalid or expired token")

    print("✅ Verified User ID:", user_response.user.id)
    print("========== TOKEN DEBUG END ==========\n")

    return user_response.user.id
