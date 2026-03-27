from sqlalchemy.orm import Session
from database import ResumeSession


async def run_resume_pipeline(resume_text: str, job_description: str, db: Session, user_id: int) -> dict:
    """
    Orchestrates: Resume Reviser → (optional) Critic
    """
    from copilot_agents.resume_reviser import run_resume_reviser

    print("\n[Resume Pipeline] Running Resume Reviser Agent...")
    revision = await run_resume_reviser(resume_text, job_description)

    session = ResumeSession(
        user_id=user_id,
        uploaded_resume_text=resume_text,
        job_description=job_description,
        revision_output=revision,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": session.id,
        "revision": revision,
    }
