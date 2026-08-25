from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.analytics import AIInsight, AIPrediction, AIRecommendation, ChatMessage
from app.services.ai_service import process_chat

router = APIRouter(prefix="/ai", tags=["AI"])

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    intent: Optional[str] = None

@router.get("/insights")
def get_insights(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    insights = db.query(AIInsight).order_by(AIInsight.created_at.desc()).all()
    return [{
        "id": i.id,
        "type": i.insight_type,
        "severity": i.severity,
        "title": i.title,
        "description": i.description,
        "evidence": i.evidence,
        "prediction": i.prediction,
        "recommendation": i.recommendation,
        "created_at": str(i.created_at)
    } for i in insights]

@router.get("/predictions")
def get_predictions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    predictions = db.query(AIPrediction).all()
    return [{
        "id": p.id,
        "type": p.prediction_type,
        "title": p.title,
        "description": p.description,
        "value": p.prediction_value,
        "confidence": p.confidence,
        "severity": p.severity,
        "evidence": p.evidence,
        "recommendation": p.recommendation,
        "created_at": str(p.created_at)
    } for p in predictions]

@router.get("/recommendations")
def get_recommendations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recommendations = db.query(AIRecommendation).filter(AIRecommendation.status == "active").all()
    return [{
        "id": r.id,
        "type": r.recommendation_type,
        "title": r.title,
        "description": r.description,
        "priority": r.priority,
        "target_role": r.target_role,
        "status": r.status,
        "created_at": str(r.created_at)
    } for r in recommendations]

@router.post("/chat", response_model=ChatResponse)
def chat_with_twin_ai(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Save user message
    user_msg = ChatMessage(user_id=current_user.id, role="user", content=request.message)
    db.add(user_msg)
    db.commit()

    # Process chat through role-checked intent pipeline
    reply_text = process_chat(request.message, current_user, db)

    # Save bot message
    bot_msg = ChatMessage(user_id=current_user.id, role="assistant", content=reply_text)
    db.add(bot_msg)
    db.commit()

    return ChatResponse(response=reply_text)

@router.get("/chat/history")
def get_chat_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    messages = db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id).order_by(ChatMessage.created_at.asc()).limit(50).all()
    return [{
        "id": m.id,
        "role": m.role,
        "content": m.content,
        "created_at": str(m.created_at)
    } for m in messages]
