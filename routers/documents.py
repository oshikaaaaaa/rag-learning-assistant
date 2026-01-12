from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from pathlib import Path
from models import DocumentInfo
from database import Database, get_db
from utils import extract_text_from_pdf, chunk_text, generate_embeddings
from config import DOCUMENTS_DIR  # <-- Added this

from fastapi import Depends

import numpy as np

router = APIRouter(prefix="/documents", tags=["documents"])



@router.get("", response_model=List[DocumentInfo])
async def get_documents(db: Database = Depends(get_db)):
    """Get list of uploaded documents"""
    return db.get_document_info()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Database = Depends(get_db)):
    """Upload and process a document"""
    try:
        # Read file
        content = await file.read()
        
        # Save file
        file_path = DOCUMENTS_DIR / file.filename
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Extract text
        if file.filename.endswith('.pdf'):
            text = extract_text_from_pdf(content)
        elif file.filename.endswith('.txt'):
            text = content.decode('utf-8')
        else:
            raise HTTPException(400, "Unsupported file type (PDF or TXT only)")
        
        # Process
        chunks = chunk_text(text)
        embeddings = generate_embeddings(chunks)
        
        # Store in database
        db.add_document(
            filename=file.filename,
            chunks=chunks,
            embeddings=embeddings,
            file_path=str(file_path),
            file_size=len(content)
        )
        
        return {
            "message": "Document uploaded successfully",
            "filename": file.filename,
            "chunks_created": len(chunks),
            "total_documents": len(db.documents_metadata)
        }
        
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

@router.delete("/{filename}")
async def delete_document(filename: str, db: Database = Depends(get_db)):
    """Delete a document"""
    # Delete file
    for doc in db.documents_metadata:
        if doc['filename'] == filename:
            Path(doc['file_path']).unlink(missing_ok=True)
            break
    
    # Remove from database
    if not db.delete_document(filename):
        raise HTTPException(404, "Document not found")
    
    # Rebuild FAISS index
    if db.document_chunks:
        texts = [c['text'] for c in db.document_chunks]
        embeddings = generate_embeddings(texts)
        db.rebuild_faiss_index(embeddings)
    else:
        db.rebuild_faiss_index(np.array([]))
    
    db.save_metadata()
    db.save_chunks()
    db.save_faiss_index()
    
    return {"message": f"Document '{filename}' deleted"}

