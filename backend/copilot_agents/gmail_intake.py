"""
Gmail Intake Agent — Agent 1 in the email pipeline.

Fetches job-related emails from a user's Gmail using their stored OAuth token.
"""
from datetime import datetime
from typing import List
from pydantic import BaseModel
from agents import Agent, Runner, function_tool
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from database import Email, User


# ==============================
# Output Schema (kept for agent pattern reference)
# ==============================
class EmailData(BaseModel):
    message_id: str
    thread_id: str
    sender: str
    subject: str
    date: str
    body_text: str


class IntakeResult(BaseModel):
    emails_found: int
    emails_new: int
    emails: List[EmailData]


# ==============================
# Runner function (called by pipeline)
# ==============================
async def run_gmail_intake(db: Session, user: User) -> List[dict]:
    """
    Fetch job-related emails from the user's Gmail using their stored token.
    Stores new ones in the database scoped to the user.
    """
    from services.gmail_service import get_gmail_service_for_user, search_emails, get_email_detail

    # Build Gmail service from user's encrypted token
    service, updated_token = get_gmail_service_for_user(user.gmail_token_encrypted)

    # If token was refreshed, save the new one
    if updated_token:
        user.gmail_token_encrypted = updated_token
        db.commit()

    # Gmail search query: Primary category only + job-related keywords + ATS domains
    query = (
        "category:primary newer_than:1d ("
        "subject:(interview OR application OR assessment OR offer OR rejection "
        "OR recruiter OR \"next steps\" OR \"phone screen\" OR \"coding challenge\" "
        "OR \"take home\" OR internship OR \"job opportunity\" OR hiring) "
        "OR from:(greenhouse.io OR lever.co OR workday OR icims OR ashbyhq.com "
        "OR smartrecruiters OR glassdoor OR linkedin.com OR indeed.com "
        "OR ziprecruiter OR hired.com OR angel.co OR extern.co))"
    )

    messages = search_emails(service, query, max_results=50)
    print(f"  [GmailIntake] Gmail API returned {len(messages)} job-related emails for {user.email}")

    new_emails = []
    for msg in messages:
        msg_id = msg["id"]

        # Skip duplicates (scoped to user)
        existing = db.query(Email).filter(
            Email.message_id == msg_id,
            Email.user_id == user.id,
        ).first()
        if existing:
            continue

        detail = get_email_detail(service, msg_id)

        # Clean HTML from body
        if detail["body_text"]:
            soup = BeautifulSoup(detail["body_text"], "html.parser")
            detail["body_text"] = soup.get_text(separator="\n", strip=True)
        if len(detail.get("body_text", "")) > 3000:
            detail["body_text"] = detail["body_text"][:3000] + "..."

        # Parse date
        parsed_date = None
        try:
            parsed_date = datetime.strptime(detail["date"], "%a, %d %b %Y %H:%M:%S %z")
        except (ValueError, TypeError):
            parsed_date = datetime.utcnow()

        db_email = Email(
            user_id=user.id,
            message_id=detail["message_id"],
            thread_id=detail["thread_id"],
            sender=detail["sender"],
            subject=detail["subject"],
            date=parsed_date,
            body_text=detail["body_text"],
            processed=False,
        )
        db.add(db_email)
        new_emails.append({
            "message_id": detail["message_id"],
            "sender": detail["sender"],
            "subject": detail["subject"],
            "date": detail["date"],
            "body_text": detail["body_text"],
        })
        print(f"    + {detail['sender'][:40]} | {detail['subject'][:50]}")

    db.commit()
    print(f"  [GmailIntake] {len(new_emails)} new emails stored for {user.email}")
    return new_emails
