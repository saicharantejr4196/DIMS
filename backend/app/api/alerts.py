from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.analytics import Alert

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("")
def get_alerts(
    severity: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Alert)
    if severity:
        query = query.filter(Alert.severity == severity.upper())
    if status:
        query = query.filter(Alert.status == status.lower())
    
    alerts = query.order_by(Alert.created_at.desc()).all()
    unread_count = db.query(Alert).filter(Alert.status == "unread").count()

    return {
        "unread_count": unread_count,
        "alerts": [{
            "id": a.id,
            "alert_type": a.alert_type,
            "severity": a.severity,
            "title": a.title,
            "description": a.description,
            "related_entity_type": a.related_entity_type,
            "related_entity_id": a.related_entity_id,
            "status": a.status,
            "created_at": str(a.created_at)
        } for a in alerts]
    }

@router.patch("/{alert_id}/read")
def mark_alert_read(alert_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.status = "read"
    db.commit()
    return {"message": "Alert marked as read", "id": alert_id}

@router.patch("/read-all")
def mark_all_read(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(Alert).filter(Alert.status == "unread").update({"status": "read"})
    db.commit()
    return {"message": "All alerts marked as read"}
