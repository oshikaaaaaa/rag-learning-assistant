from pathlib import Path

from dotenv import load_dotenv
import os

load_dotenv()  # loads .env file



# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Model Configuration
EMBEDDING_DIM = 384
EMBEDDING_MODEL_NAME = 'all-MiniLM-L6-v2'
GEMINI_MODEL_NAME = 'gemini-2.5-flash'

# Text Processing
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Storage Paths
STORAGE_DIR = Path("rag_storage")
DOCUMENTS_DIR = STORAGE_DIR / "documents"
INDEX_DIR = STORAGE_DIR / "indexes"
METADATA_FILE = STORAGE_DIR / "metadata.json"
PROGRESS_FILE = STORAGE_DIR / "learning_progress.json"
CHUNKS_FILE = STORAGE_DIR / "chunks.pkl"
FAISS_INDEX_FILE = INDEX_DIR / "faiss.index"

# Create directories
def setup_directories():
    """Create all required directories"""
    for dir_path in [STORAGE_DIR, DOCUMENTS_DIR, INDEX_DIR]:
        dir_path.mkdir(exist_ok=True)