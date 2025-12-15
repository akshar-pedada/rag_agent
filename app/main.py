from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from app.routes import chat, ingest, user, auth

app = FastAPI(title="LangGraph RAG Agent")

# -------------------------------
# CORS (optional)
# -------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# Routers
# -------------------------------
app.include_router(auth.router)     # /auth/signup, /auth/login
app.include_router(chat.router)     # /chat (protected)
app.include_router(ingest.router)   # /ingest
app.include_router(user.router)     # /user/history (protected)


# -------------------------------
# Basic endpoints
# -------------------------------
@app.get("/")
def root():
    return {"message": "RAG Agent API is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="LangGraph RAG Agent",
        version="1.0.0",
        description="RAG backend with Supabase Auth, Ingestion, and Hybrid Retrieval",
        routes=app.routes,
    )

    # Ensure components exist
    openapi_schema.setdefault("components", {})
    openapi_schema["components"].setdefault("securitySchemes", {})

    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }


    app.openapi_schema = openapi_schema
    return openapi_schema

app.openapi = custom_openapi
