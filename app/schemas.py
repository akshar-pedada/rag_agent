from pydantic import BaseModel

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str

class UploadRequest(BaseModel):
    file_path: str

class IngestResponse(BaseModel):
    status: str

class HistoryItem(BaseModel):
    message: str
    response: str
    created_at: str

class HistoryResponse(BaseModel):
    user_id: str
    history: list[HistoryItem]
