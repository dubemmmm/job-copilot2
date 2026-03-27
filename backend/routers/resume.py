from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db, ResumeSession, User
from auth import get_current_user

router = APIRouter()


class ResumeAnalyzeRequest(BaseModel):
    resume_text: str
    job_description: str


@router.post("/analyze")
async def analyze_resume(req: ResumeAnalyzeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Analyze resume against a job description using the Resume Revision Agent."""
    from pipelines.resume_pipeline import run_resume_pipeline
    result = await run_resume_pipeline(req.resume_text, req.job_description, db, user.id)
    return result


@router.get("/sessions")
def list_sessions(limit: int = 20, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """List past resume revision sessions for the logged-in user."""
    sessions = db.query(ResumeSession).filter(ResumeSession.user_id == user.id).order_by(ResumeSession.created_at.desc()).limit(limit).all()
    return [
        {
            "id": s.id,
            "job_description_preview": s.job_description[:100] if s.job_description else "",
            "revision_output": s.revision_output,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
        for s in sessions
    ]
