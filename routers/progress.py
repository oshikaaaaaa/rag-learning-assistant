"""Learning progress tracking endpoints"""

from fastapi import APIRouter, HTTPException
from database import Database, get_db
from fastapi import Depends

router = APIRouter(prefix="/progress", tags=["progress"])

@router.get("")
async def get_progress(db: Database = Depends(get_db)):
    """Get learning progress"""
    quiz_history = db.learning_data.get("quiz_history", [])
    wrong_questions = db.learning_data.get("wrong_questions", [])
    topic_performance = db.learning_data.get("topic_performance", {})
    
    # Calculate stats
    total_questions = sum(q["total"] for q in quiz_history)
    correct_answers = sum(q["score"] for q in quiz_history)
    accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0
    
    # Find weak topics
    weak_topics = {
        topic: round(perf["correct"] / perf["total"] * 100, 2)
        for topic, perf in topic_performance.items()
        if perf["total"] > 0 and (perf["correct"] / perf["total"] * 100) < 70
    }
    
    return {
        "total_quizzes": len(quiz_history),
        "total_questions": total_questions,
        "correct_answers": correct_answers,
        "overall_accuracy": round(accuracy, 2),
        "weak_topics": weak_topics,
        "recent_attempts": quiz_history[-10:],
        "wrong_questions": [q for q in wrong_questions if not q.get("retaken")],
        "topic_performance": topic_performance
    }

@router.post("/mark-retaken/{question_index}")
async def mark_retaken(question_index: int, db: Database = Depends(get_db)):
    """Mark question as retaken"""
    if question_index < len(db.learning_data.get("wrong_questions", [])):
        db.learning_data["wrong_questions"][question_index]["retaken"] = True
        db.save_learning_progress()
        return {"message": "Marked as retaken"}
    raise HTTPException(404, "Question not found")
