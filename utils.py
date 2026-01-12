# utils.py
import io
import PyPDF2
import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer
import google.generativeai as genai
from config import *

# Initialize AI models
embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel(GEMINI_MODEL_NAME)



def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    pdf_file = io.BytesIO(file_content)
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    return "".join(page.extract_text() for page in pdf_reader.pages)

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, 
               overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        start += chunk_size - overlap
    return chunks

# ===== Embeddings =====

def generate_embeddings(texts: List[str]) -> np.ndarray:
    """Generate embeddings for a list of texts"""
    return embedding_model.encode(texts)

# ===== AI Generation =====

def generate_chat_response(context: str, question: str) -> str:
    """Generate a chat response using Gemini"""
    prompt = f"""You are a helpful learning assistant. Use the following context to answer the question.
If the answer is not in the context, say so clearly.

Context:
{context}

Question: {question}

Answer:"""
    
    response = gemini_model.generate_content(prompt)
    return response.text

def generate_quiz(context: str, num_questions: int) -> str:
    """Generate quiz questions using Gemini"""
    prompt = f"""Generate {num_questions} multiple-choice questions based on this content.

Return ONLY a JSON array (no markdown, no preamble):
[
  {{
    "question": "Question text?",
    "options": ["A", "B", "C", "D"],
    "correct_answer": 0
  }}
]

Content:
{context}"""
    
    response = gemini_model.generate_content(prompt)
    return response.text
