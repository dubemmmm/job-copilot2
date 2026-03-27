from sqlalchemy.orm import Session
from database import User


async def run_email_pipeline(db: Session, user: User) -> dict:
    """
    Orchestrates: Gmail Intake → Email Classifier → Tracker Updater
    Scoped to the logged-in user's Gmail account.
    """
    from copilot_agents.gmail_intake import run_gmail_intake
    from copilot_agents.email_classifier import run_email_classifier
    from copilot_agents.tracker_updater import run_tracker_updater

    # Step 1: Fetch new job-related emails from user's Gmail
    print(f"\n[Pipeline] Step 1: Gmail Intake Agent running for user {user.email}...")
    emails = await run_gmail_intake(db, user)
    if not emails:
        print("[Pipeline] No new emails found.")
        return {"emails_fetched": 0, "classified": 0, "tracked": 0}

    # Step 2: Classify each email using LLM
    print(f"\n[Pipeline] Step 2: Classifying {len(emails)} emails...")
    classifications = await run_email_classifier(emails, db)

    # Step 3: Update the application tracker
    print(f"\n[Pipeline] Step 3: Updating tracker...")
    tracker_result = await run_tracker_updater(classifications, db, user.id)

    summary = {
        "emails_fetched": len(emails),
        "classified": len(classifications),
        "tracked": tracker_result,
    }
    print(f"\n[Pipeline] Complete: {summary}")
    return summary
