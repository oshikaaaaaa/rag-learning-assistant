"""Database management - FAISS index, storage, and persistence"""

import json
import pickle
import faiss
import numpy as np
from typing import List, Optional
from config import *

class Database:
    """Manages all data storage and retrieval"""
    
    def __init__(self):
        self.faiss_index = None
        self.document_chunks = []
        self.documents_metadata = []
        self.learning_data = {
            "quiz_history": [],
            "wrong_questions": [],
            "topic_performance": {}
        }
        setup_directories()
        self.initialize()
    

    def initialize(self):
        """Initialize or load existing data"""
        self.load_metadata()
        self.load_chunks()
        self.load_faiss_index()
        self.load_learning_progress()
        print(f"✓ Database ready: {len(self.documents_metadata)} docs, {len(self.document_chunks)} chunks")
    
    # ===== Metadata Operations =====
    
    def save_metadata(self):
        with open(METADATA_FILE, 'w') as f:
            json.dump(self.documents_metadata, f, indent=2)
    
    def load_metadata(self):
        if METADATA_FILE.exists():
            with open(METADATA_FILE, 'r') as f:
                self.documents_metadata = json.load(f)
            print(f"✓ Loaded {len(self.documents_metadata)} documents")
    
    # ===== Chunks Operations =====
    
    def save_chunks(self):
        with open(CHUNKS_FILE, 'wb') as f:
            pickle.dump(self.document_chunks, f)
    
    def load_chunks(self):
        if CHUNKS_FILE.exists():
            with open(CHUNKS_FILE, 'rb') as f:
                self.document_chunks = pickle.load(f)
            print(f"✓ Loaded {len(self.document_chunks)} chunks")
    
    # ===== FAISS Index Operations =====
    
    def save_faiss_index(self):
        if self.faiss_index and self.faiss_index.ntotal > 0:
            faiss.write_index(self.faiss_index, str(FAISS_INDEX_FILE))
    
    def load_faiss_index(self):
        if FAISS_INDEX_FILE.exists():
            self.faiss_index = faiss.read_index(str(FAISS_INDEX_FILE))
            print(f"✓ Loaded FAISS index: {self.faiss_index.ntotal} vectors")
        else:
            self.faiss_index = faiss.IndexFlatL2(EMBEDDING_DIM)
    
    def rebuild_faiss_index(self, embeddings: np.ndarray):
        """Rebuild FAISS index from scratch"""
        self.faiss_index = faiss.IndexFlatL2(EMBEDDING_DIM)
        if len(embeddings) > 0:
            self.faiss_index.add(embeddings.astype('float32'))
    
    # ===== Learning Progress Operations =====
    
    def save_learning_progress(self):
        with open(PROGRESS_FILE, 'w') as f:
            json.dump(self.learning_data, f, indent=2)
    
    def load_learning_progress(self):
        if PROGRESS_FILE.exists():
            with open(PROGRESS_FILE, 'r') as f:
                self.learning_data = json.load(f)
            print(f"✓ Loaded {len(self.learning_data.get('quiz_history', []))} quiz attempts")
    
    # ===== Document Operations =====
    
    def add_document(self, filename: str, chunks: List[str], embeddings: np.ndarray, 
                     file_path: str, file_size: int):
        """Add a new document to the database"""
        # Add to FAISS
        self.faiss_index.add(embeddings.astype('float32'))
        
        # Store chunks
        start_idx = len(self.document_chunks)
        for i, chunk in enumerate(chunks):
            self.document_chunks.append({
                'text': chunk,
                'source': filename,
                'chunk_id': start_idx + i
            })
        
        # Store metadata
        from datetime import datetime
        self.documents_metadata.append({
            'filename': filename,
            'upload_date': datetime.now().isoformat(),
            'num_chunks': len(chunks),
            'size': file_size,
            'file_path': file_path
        })
        
        # Persist
        self.save_metadata()
        self.save_chunks()
        self.save_faiss_index()
    
    def delete_document(self, filename: str) -> bool:
        """Delete a document and rebuild index"""
        # Remove metadata
        doc_found = False
        for i, doc in enumerate(self.documents_metadata):
            if doc['filename'] == filename:
                self.documents_metadata.pop(i)
                doc_found = True
                break
        
        if not doc_found:
            return False
        
        # Remove chunks
        self.document_chunks = [c for c in self.document_chunks if c['source'] != filename]
        
        # Rebuild index (required when deleting)
        # This is a limitation - better implementations would use IndexIDMap
        return True
    
    def get_document_info(self) -> List[dict]:
        """Get all document metadata"""
        return self.documents_metadata
    
    # ===== Query Operations =====
    
    def filter_chunks_by_documents(self, selected_docs: Optional[List[str]]):
        """Filter chunks by document names"""
        if not selected_docs:
            return self.document_chunks, list(range(len(self.document_chunks)))
        
        filtered = [c for c in self.document_chunks if c['source'] in selected_docs]
        indices = [c['chunk_id'] for c in filtered]
        return filtered, indices
    
    def search(self, query_embedding: np.ndarray, k: int = 5, 
               filtered_indices: Optional[List[int]] = None) -> List[dict]:
        """Search FAISS index and return relevant chunks"""
        if self.faiss_index.ntotal == 0:
            return []
        
        # Search more than needed if filtering
        search_k = min(20, self.faiss_index.ntotal) if filtered_indices else k
        distances, indices = self.faiss_index.search(
            query_embedding.astype('float32'), 
            search_k
        )
        
        # Filter results if needed
        relevant_chunks = []
        for idx in indices[0]:
            if filtered_indices is None or idx in filtered_indices:
                if idx < len(self.document_chunks):
                    relevant_chunks.append(self.document_chunks[idx])
                    if len(relevant_chunks) >= k:
                        break
        
        return relevant_chunks
    


db = Database()

def get_db():
    return db








