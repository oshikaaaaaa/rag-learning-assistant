
from fastapi import APIRouter, HTTPException
from models import ChatRequest, ChatResponse
from database import Database, get_db
from fastapi import Depends
from utils import generate_embeddings, generate_chat_response
import numpy as np

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Database = Depends(get_db)):
    """Chat with RAG assistant"""
    if not db.document_chunks:
        raise HTTPException(400, "No documents uploaded")
    
    try:
        # Filter chunks
        filtered_chunks, filtered_indices = db.filter_chunks_by_documents(
            request.selected_documents
        )
        
        if not filtered_chunks:
            raise HTTPException(400, "No content for selected documents")
        
        # Search
        query_embedding = generate_embeddings([request.message])
        relevant_chunks = db.search(
            query_embedding, 
            k=5, 
            filtered_indices=filtered_indices
        )
        
        if not relevant_chunks:
            relevant_chunks = filtered_chunks[:5]
        
        # Generate response
        context = "\n\n".join(chunk['text'] for chunk in relevant_chunks)
        sources = list(set(chunk['source'] for chunk in relevant_chunks))
        response = generate_chat_response(context, request.message)
        
        return ChatResponse(response=response, sources=sources)
        
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

