from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from database import get_db, Application, User
from auth import get_current_user

router = APIRouter()


class ManualApplicationRequest(BaseModel):
    company: str
    role: str
    stage: str
    date_applied: Optional[str] = None
    notes: Optional[str] = ""


@router.get("/")
def list_applications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """List all tracked job applications for the logged-in user."""
    apps = db.query(Application).filter(Application.user_id == user.id).order_by(Application.last_updated.desc()).all()
    return [
        {
            "id": a.id,
            "company": a.company,
            "role": a.role,
            "current_stage": a.current_stage,
            "last_updated": a.last_updated.isoformat() if a.last_updated else None,
            "notes": a.notes,
            "next_action": a.next_action,
            "source_message_id": a.source_message_id,
            "status_history": a.status_history or [],
        }
        for a in apps
    ]


@router.post("/")
def create_application(req: ManualApplicationRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Manually add an application to the tracker."""
    app = Application(
        user_id=user.id,
        company=req.company,
        role=req.role,
        current_stage=req.stage,
        last_updated=datetime.utcnow(),
        notes=req.notes or "",
        next_action=req.notes or "",
        source_message_id=None,
        status_history=[{
            "stage": req.stage,
            "date": datetime.utcnow().isoformat(),
            "source": "manual",
        }],
    )
    db.add(app)
    db.commit()
    db.refresh(app)
    return {
        "id": app.id,
        "company": app.company,
        "role": app.role,
        "current_stage": app.current_stage,
        "last_updated": app.last_updated.isoformat(),
        "notes": app.notes,
        "source": "manual",
    }


@router.get("/{app_id}")
def get_application(app_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get a single application with full history."""
    app = db.query(Application).filter(Application.id == app_id, Application.user_id == user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return {
        "id": app.id,
        "company": app.company,
        "role": app.role,
        "current_stage": app.current_stage,
        "last_updated": app.last_updated.isoformat() if app.last_updated else None,
        "notes": app.notes,
        "next_action": app.next_action,
        "source_message_id": app.source_message_id,
        "status_history": app.status_history or [],
        "created_at": app.created_at.isoformat() if app.created_at else None,
    }


@router.delete("/{app_id}")
def delete_application(app_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Remove an application."""
    app = db.query(Application).filter(Application.id == app_id, Application.user_id == user.id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(app)
    db.commit()
    return {"status": "deleted", "id": app_id}
