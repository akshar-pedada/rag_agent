from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.core.docling_parser import parse_pdf
from app.core.chunker import chunk_markdown
from app.core.vectorstore import get_vectorstore
from app.core.auth import verify_supabase_token
from app.schemas import IngestResponse
import shutil
import os

router = APIRouter()

@router.post("/ingest", response_model=IngestResponse)
async def ingest_pdf(
    file: UploadFile = File(...),
    user_id: str = Depends(verify_supabase_token)
):
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file name provided")

    # Create a temporary directory if it doesn't exist
    temp_dir = "temp"
    os.makedirs(temp_dir, exist_ok=True)
    
    # Save the uploaded file to the temporary directory
    file_path = os.path.join(temp_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

        #
        
    md = parse_pdf(file_path)
    chunks = await chunk_markdown(md)
    vectordb = get_vectorstore()
    
    # Add metadata for user isolation
    metadatas = [{"user_id": user_id} for _ in chunks]
    vectordb.add_texts(texts=chunks, metadatas=metadatas)
    
    # Clean up the temporary file
    os.remove(file_path)
    #try and check whether temp is deleted
    if not os.listdir(temp_dir):
        os.rmdir(temp_dir)
    
    return IngestResponse(status="Ingested successfully")
