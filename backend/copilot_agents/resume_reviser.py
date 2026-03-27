"""
Resume Revision Agent — Agent 4.

Uses the agents framework pattern (Agent, Runner, output_type)
to analyze a resume against a job description and suggest improvements.
"""
from typing import List
from pydantic import BaseModel
from agents import Agent, Runner
from prompts.reviser_prompt import REVISER_INSTRUCTIONS


# ==============================
# Output Schema
# ==============================
class BulletRevision(BaseModel):
    original: str
    revised: str
    explanation: str


class ResumeRevisionResult(BaseModel):
    alignment_summary: str
    matched_keywords: List[str]
    missing_keywords: List[str]
    bullet_revisions: List[BulletRevision]
    recommended_next_step: str


# ==============================
# Agent Definition
# ==============================
resume_reviser_agent = Agent(
    name="ResumeReviserAgent",
    instructions=REVISER_INSTRUCTIONS,
    tools=[],
    output_type=ResumeRevisionResult,
)


# ==============================
# Prompt Builder
# ==============================
def build_reviser_prompt(resume_text: str, job_description: str) -> str:
    return f"""
Analyze the following resume against the job description.

=== RESUME ===
{resume_text}

=== JOB DESCRIPTION ===
{job_description}

Compare them and provide:
1. An alignment summary
2. Keywords that already match
3. Keywords that are missing from the resume
4. Specific bullet point revisions (reframe existing experience, do NOT fabricate)
5. A recommended next step
""".strip()


# ==============================
# Runner function (called by pipeline)
# ==============================
async def run_resume_reviser(resume_text: str, job_description: str) -> dict:
    """
    Run the Resume Reviser Agent and return structured revision suggestions.
    """
    result = await Runner.run(
        resume_reviser_agent,
        build_reviser_prompt(resume_text, job_description),
    )
    revision: ResumeRevisionResult = result.final_output
    print(f"  [ResumeReviser] Found {len(revision.matched_keywords)} matches, "
          f"{len(revision.missing_keywords)} gaps, "
          f"{len(revision.bullet_revisions)} revision suggestions")
    return revision.model_dump()
