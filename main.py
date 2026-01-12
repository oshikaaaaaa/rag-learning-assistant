"""FastAPI application entry point"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from database import db, get_db
from routers import documents, chat, quiz, progress
from config import STORAGE_DIR
# Create FastAPI app
app = FastAPI(title="RAG Learning Assistant API", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include each router once (routes use Depends(get_db))
for router_module in [documents, chat, quiz, progress]:
    app.include_router(router_module.router)

# DEBUG: log all registered routes so you can confirm routers were included
import logging
logger = logging.getLogger("uvicorn")  # uvicorn prints INFO-level logs to console
for r in app.routes:
    path = getattr(r, "path", None)
    methods = getattr(r, "methods", None)
    endpoint = getattr(r, "endpoint", None)
    logger.info(f"Registered route: path={path} methods={methods} endpoint={endpoint}")
    print(f"Registered route: path={path} methods={methods} endpoint={endpoint}")
# ...existing code...
@app.get("/")
async def root():
    return {
        "message": "RAG Learning Assistant API",
        "version": "2.0.0",
        "status": "healthy",
        "documents": len(db.documents_metadata),
        "chunks": len(db.document_chunks)
    }



@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    return {
        "total_documents": len(db.documents_metadata),
        "total_chunks": len(db.document_chunks),
        "index_size": db.faiss_index.ntotal if db.faiss_index else 0,
        "embedding_model": "all-MiniLM-L6-v2",
        "llm_model": "gemini-1.5-flash",
        "storage_enabled": True,
        "storage_path": str(STORAGE_DIR)
    }



@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "documents": len(db.documents_metadata),
        "chunks": len(db.document_chunks),
        "vectors": db.faiss_index.ntotal if db.faiss_index else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)









































