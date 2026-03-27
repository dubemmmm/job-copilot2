"""
Email Classification Agent — Agent 2 in the email pipeline.

Uses the agents framework pattern (Agent, Runner, output_type)
to classify job emails into hiring pipeline stages via LLM.
"""
import asyncio
from typing import List, Literal
from pydantic import BaseModel
from agents import Agent, Runner, ModelSettings
from sqlalchemy.orm import Session
from database import Email
from prompts.classifier_prompt import CLASSIFIER_INSTRUCTIONS

BATCH_SIZE = 5  # Process emails in small batches to stay under token limits


# ==============================
# Output Schema
# ==============================
class ClassificationResult(BaseModel):
    message_id: str
    is_job_related: bool
    company: str
    role: str
    stage: Literal[
        "Applied/Confirmation",
        "Assessment",
        "Interview",
        "Rejection",
        "Offer",
        "Follow-up/Recruiter Outreach",
        "Other",
    ]
    confidence: int
    reasoning_summary: str
    action_flag: str


class ClassificationBatch(BaseModel):
    results: List[ClassificationResult]


# ==============================
# Agent Definition
# ==============================
email_classifier_agent = Agent(
    name="EmailClassifierAgent",
    instructions=CLASSIFIER_INSTRUCTIONS,
    tools=[],
    model="gpt-4o-mini",
    output_type=ClassificationBatch,
)


# ==============================
# Prompt Builder
# ==============================
def build_classifier_prompt(emails: List[dict]) -> str:
    """Build a prompt with all emails for batch classification."""
    prompt = "Classify each of the following emails. Return a result for EACH email.\n\n"

    for i, email in enumerate(emails, 1):
        prompt += f"--- Email {i} ---\n"
        prompt += f"Message ID: {email['message_id']}\n"
        prompt += f"From: {email['sender']}\n"
        prompt += f"Subject: {email['subject']}\n"
        prompt += f"Date: {email['date']}\n"
        prompt += f"Body:\n{email['body_text'][:500]}\n\n"

    prompt += f"\nClassify all {len(emails)} emails above. Return one result per email."
    return prompt


# ==============================
# Runner function (called by pipeline)
# ==============================
async def run_email_classifier(emails: List[dict], db: Session) -> List[dict]:
    """
    Run the Email Classifier Agent in small batches to stay under token limits.
    Updates the DB with classification results.
    Returns list of classification dicts for the next pipeline stage.
    """
    if not emails:
        return []

    classifications = []

    # Process in batches
    for i in range(0, len(emails), BATCH_SIZE):
        batch_emails = emails[i:i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        total_batches = (len(emails) + BATCH_SIZE - 1) // BATCH_SIZE
        print(f"  [Classifier] Processing batch {batch_num}/{total_batches} ({len(batch_emails)} emails)...")

        try:
            result = await Runner.run(
                email_classifier_agent,
                build_classifier_prompt(batch_emails),
            )
            batch: ClassificationBatch = result.final_output

            for cr in batch.results:
                # Update the email record in DB
                db_email = db.query(Email).filter(Email.message_id == cr.message_id).first()
                if db_email:
                    db_email.processed = True
                    db_email.classified_stage = cr.stage if cr.is_job_related else "Not Job Related"
                    db_email.classification_result = cr.model_dump()

                classifications.append(cr.model_dump())
                stage_label = cr.stage if cr.is_job_related else "NOT JOB RELATED"
                print(f"    {cr.company} / {cr.role} → {stage_label} ({cr.confidence}%)")

        except Exception as e:
            print(f"  [Classifier] Batch {batch_num} failed: {e}")
            # Mark emails in this batch as unprocessed so they can be retried
            for email in batch_emails:
                classifications.append({
                    "message_id": email["message_id"],
                    "is_job_related": False,
                    "company": "Unknown",
                    "role": "Unknown",
                    "stage": "Other",
                    "confidence": 0,
                    "reasoning_summary": f"Classification failed: {str(e)[:100]}",
                    "action_flag": "retry",
                })

        # Small delay between batches to respect rate limits
        if i + BATCH_SIZE < len(emails):
            await asyncio.sleep(2)

    db.commit()
    return classifications
