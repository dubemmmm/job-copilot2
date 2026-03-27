from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Email, User
from auth import get_current_user

router = APIRouter()


@router.post("/run")
async def run_scan(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Trigger the email intake + classification pipeline for the logged-in user."""
    if not user.gmail_connected or not user.gmail_token_encrypted:
        raise HTTPException(status_code=400, detail="Gmail not connected. Please connect Gmail first.")

    from pipelines.email_pipeline import run_email_pipeline
    result = await run_email_pipeline(db, user)
    return {"status": "completed", "result": result}


@router.get("/emails")
def get_recent_emails(limit: int = 50, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Return recent fetched emails for the logged-in user."""
    emails = db.query(Email).filter(Email.user_id == user.id).order_by(Email.created_at.desc()).limit(limit).all()
    return [
        {
            "id": e.id,
            "message_id": e.message_id,
            "sender": e.sender,
            "subject": e.subject,
            "date": e.date.isoformat() if e.date else None,
            "body_preview": e.body_text[:200] if e.body_text else "",
            "processed": e.processed,
            "classified_stage": e.classified_stage,
            "classification_result": e.classification_result,
        }
        for e in emails
    ]


@router.get("/status")
def scan_status():
    """Return last scan time and next scheduled scan."""
    from scheduler import get_scan_status
    return get_scan_status()
