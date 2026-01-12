"""Pydantic models for request/response validation"""

from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str
    selected_documents: Optional[List[str]] = None

class ChatResponse(BaseModel):
    response: str
    sources: List[str]

class QuizRequest(BaseModel):
    num_questions: int = 5
    selected_documents: Optional[List[str]] = None

class Question(BaseModel):
    question: str
    options: List[str]
    correct_answer: int

class QuizResponse(BaseModel):
    questions: List[Question]

class QuizSubmission(BaseModel):
    quiz_id: str
    selected_documents: List[str]
    questions: List[dict]
    user_answers: List[int]

class DocumentInfo(BaseModel):
    filename: str
    upload_date: str
    num_chunks: int
    size: int
    file_path: str

