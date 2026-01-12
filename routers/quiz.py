"""Quiz generation and submission endpoints"""

from fastapi import APIRouter, HTTPException
from models import QuizRequest, QuizResponse, Question, QuizSubmission
from database import Database, get_db
from fastapi import Depends
from utils import generate_quiz
import numpy as np
import json
from datetime import datetime

router = APIRouter(prefix="/quiz", tags=["quiz"])

@router.post("/generate-quiz", response_model=QuizResponse)
async def generate_quiz_endpoint(request: QuizRequest, db: Database = Depends(get_db)):
    """Generate a quiz"""
    if not db.document_chunks:
        raise HTTPException(400, "No documents uploaded")
    
    try:
        # Filter and sample chunks
        filtered_chunks, _ = db.filter_chunks_by_documents(request.selected_documents)
        if not filtered_chunks:
            raise HTTPException(400, "No content for selected documents")
        
        sample_size = min(10, len(filtered_chunks))
        sample_chunks = np.random.choice(filtered_chunks, sample_size, replace=False)
        context = "\n\n".join(chunk['text'] for chunk in sample_chunks)
        
        # Generate quiz
        response_text = generate_quiz(context, request.num_questions)
        
        # Parse JSON
        response_text = response_text.strip()
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0]
        
        questions_data = json.loads(response_text.strip())
        questions = [Question(**q) for q in questions_data[:request.num_questions]]
        
        return QuizResponse(questions=questions)
        
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

@router.post("/submit")
async def submit_quiz(submission: QuizSubmission, db: Database = Depends(get_db)):
    """Submit quiz and track progress"""
    try:
        # Calculate score
        correct = sum(1 for i, q in enumerate(submission.questions) 
                     if submission.user_answers[i] == q['correct_answer'])
        total = len(submission.questions)
        percentage = (correct / total * 100) if total > 0 else 0
        
        # Store attempt
        attempt = {
            "quiz_id": submission.quiz_id,
            "timestamp": datetime.now().isoformat(),
            "selected_documents": submission.selected_documents or ["All Documents"],
            "questions": submission.questions,
            "user_answers": submission.user_answers,
            "score": correct,
            "total": total,
            "percentage": percentage
        }
        db.learning_data["quiz_history"].append(attempt)
        
        # Track wrong answers
        for i, q in enumerate(submission.questions):
            if submission.user_answers[i] != q['correct_answer']:
                db.learning_data["wrong_questions"].append({
                    "question": q['question'],
                    "options": q['options'],
                    "correct_answer": q['correct_answer'],
                    "user_answer": submission.user_answers[i],
                    "topic": submission.selected_documents[0] if submission.selected_documents else "Mixed",
                    "timestamp": datetime.now().isoformat(),
                    "retaken": False
                })
        
        # Update performance
        for doc in (submission.selected_documents or ["All Documents"]):
            if doc not in db.learning_data["topic_performance"]:
                db.learning_data["topic_performance"][doc] = {"correct": 0, "total": 0}
            db.learning_data["topic_performance"][doc]["correct"] += correct
            db.learning_data["topic_performance"][doc]["total"] += total
        
        db.save_learning_progress()
        
        return {
            "message": "Quiz submitted",
            "score": correct,
            "total": total,
            "percentage": round(percentage, 2)
        }
        
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")