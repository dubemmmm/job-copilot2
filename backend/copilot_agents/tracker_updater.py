"""
Tracker Update Agent — Agent 3 in the email pipeline.

Deterministic agent that updates the Application tracker based on
classification results. Uses the agents framework pattern.
"""
from datetime import datetime
from typing import List, Literal
from pydantic import BaseModel
from agents import Agent, Runner
from sqlalchemy.orm import Session
from database import Application


# ==============================
# Stage Ordering
# ==============================
STAGE_ORDER = {
    "Applied/Confirmation": 1,
    "Assessment": 2,
    "Interview": 3,
    "Offer": 4,
    "Rejection": 99,  # Terminal
}


NEXT_ACTIONS = {
    "Applied/Confirmation": "Wait for response — follow up in 1 week if no reply",
    "Assessment": "Complete the assessment/challenge promptly",
    "Interview": "Prepare interview responses and research the company",
    "Offer": "Review offer details and negotiate if needed",
    "Rejection": "Send thank-you note — request feedback if appropriate",
    "Follow-up/Recruiter Outreach": "Respond to recruiter within 24 hours",
    "Other": "Review and take appropriate action",
}


# ==============================
# Output Schema
# ==============================
class TrackerAction(BaseModel):
    company: str
    role: str
    action: Literal["created", "updated", "skipped"]
    old_stage: str
    new_stage: str
    reason: str


class TrackerUpdateResult(BaseModel):
    actions: List[TrackerAction]
    created_count: int
    updated_count: int
    skipped_count: int


# ==============================
# Agent Definition
# ==============================
tracker_update_agent = Agent(
    name="TrackerUpdateAgent",
    instructions="""
You are a Tracker Update Agent. You receive email classification results and decide
how to update the job application tracker.

Rules:
1. For each job-related email, check if an application already exists (by company + role).
2. If no existing application: CREATE a new record.
3. If existing application: only UPDATE the stage if the new stage is LATER in the pipeline.
   Stage ordering: Applied/Confirmation < Assessment < Interview < Offer. Rejection is terminal.
4. NEVER downgrade a stage (e.g., don't go from Interview back to Applied).
5. If the stage is ambiguous or the same, SKIP the update but note it.
6. Set an appropriate next_action based on the new stage.

Report what you did for each email.
""",
    tools=[],
    output_type=TrackerUpdateResult,
)


# ==============================
# Runner function (called by pipeline)
# ==============================
async def run_tracker_updater(classifications: List[dict], db: Session, user_id: int = None) -> dict:
    """
    Update the application tracker based on classification results.
    Scoped to the user if user_id is provided.
    """
    created = 0
    updated = 0
    skipped = 0

    for cl in classifications:
        if not cl.get("is_job_related"):
            continue

        company = cl.get("company", "Unknown")
        role = cl.get("role", "Unknown")
        new_stage = cl.get("stage", "Other")
        message_id = cl.get("message_id", "")

        # Check for existing application (scoped to user)
        query = db.query(Application).filter(
            Application.company.ilike(f"%{company}%"),
            Application.role.ilike(f"%{role}%"),
        )
        if user_id:
            query = query.filter(Application.user_id == user_id)
        existing = query.first()

        if not existing:
            # Create new application
            app = Application(
                user_id=user_id,
                company=company,
                role=role,
                current_stage=new_stage,
                last_updated=datetime.utcnow(),
                notes=f"Auto-created from email classification",
                next_action=NEXT_ACTIONS.get(new_stage, ""),
                source_message_id=message_id,
                status_history=[{
                    "stage": new_stage,
                    "date": datetime.utcnow().isoformat(),
                    "source": "email_classification",
                }],
            )
            db.add(app)
            created += 1
            print(f"  [Tracker] CREATED: {company} / {role} → {new_stage}")
        else:
            # Check if we should update
            current_order = STAGE_ORDER.get(existing.current_stage, 0)
            new_order = STAGE_ORDER.get(new_stage, 0)

            if new_order > current_order:
                # Upgrade stage
                old_stage = existing.current_stage
                existing.current_stage = new_stage
                existing.last_updated = datetime.utcnow()
                existing.next_action = NEXT_ACTIONS.get(new_stage, "")

                history = existing.status_history or []
                history.append({
                    "stage": new_stage,
                    "date": datetime.utcnow().isoformat(),
                    "source": "email_classification",
                    "previous_stage": old_stage,
                })
                existing.status_history = history
                updated += 1
                print(f"  [Tracker] UPDATED: {company} / {role} → {old_stage} → {new_stage}")
            else:
                skipped += 1
                # Add note about the duplicate/same-stage email
                existing.notes = (existing.notes or "") + f"\n[{datetime.utcnow().isoformat()}] Received {new_stage} email (no stage change)"
                print(f"  [Tracker] SKIPPED: {company} / {role} — already at {existing.current_stage}")

    db.commit()
    return {"created": created, "updated": updated, "skipped": skipped}
