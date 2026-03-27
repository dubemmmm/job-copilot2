"""
Critic Agent — Agent 5 (optional quality check).

Uses the agents framework pattern (Agent, Runner, output_type)
to review other agents' outputs and flag issues.
"""
from typing import List, Literal
from pydantic import BaseModel
from agents import Agent, Runner
from prompts.critic_prompt import CRITIC_INSTRUCTIONS


# ==============================
# Output Schema
# ==============================
class CriticIssue(BaseModel):
    field: str
    issue: str
    severity: Literal["low", "medium", "high"]
    suggestion: str


class CriticVerdict(BaseModel):
    verdict: Literal["approved", "flagged", "needs_correction"]
    issues: List[CriticIssue]
    corrected_output: str
    summary: str


# ==============================
# Agent Definition
# ==============================
critic_agent = Agent(
    name="CriticAgent",
    instructions=CRITIC_INSTRUCTIONS,
    tools=[],
    output_type=CriticVerdict,
)


# ==============================
# Runner functions
# ==============================
async def review_classification(classification_result: dict, original_email: dict) -> dict:
    """Review an email classification for quality."""
    import json
    prompt = f"""
Review this email classification for accuracy:

=== ORIGINAL EMAIL ===
From: {original_email.get('sender', '')}
Subject: {original_email.get('subject', '')}
Body: {original_email.get('body_text', '')[:1500]}

=== CLASSIFICATION RESULT ===
{json.dumps(classification_result, indent=2)}

Check for: hallucinated company names, unjustified stage labels, confidence scores that don't match evidence.
""".strip()

    result = await Runner.run(critic_agent, prompt)
    verdict: CriticVerdict = result.final_output
    print(f"  [Critic] Classification review: {verdict.verdict}")
    return verdict.model_dump()


async def review_resume_revision(revision_result: dict, resume_text: str, job_description: str) -> dict:
    """Review a resume revision for quality."""
    import json
    prompt = f"""
Review this resume revision for quality:

=== ORIGINAL RESUME (first 1000 chars) ===
{resume_text[:1000]}

=== JOB DESCRIPTION (first 1000 chars) ===
{job_description[:1000]}

=== REVISION OUTPUT ===
{json.dumps(revision_result, indent=2)}

Check for: fabricated experience, generic suggestions, missing important JD keywords.
""".strip()

    result = await Runner.run(critic_agent, prompt)
    verdict: CriticVerdict = result.final_output
    print(f"  [Critic] Resume revision review: {verdict.verdict}")
    return verdict.model_dump()
