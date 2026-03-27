"""
Generate the AI Job Search Copilot architecture diagram using Graphviz.
Outputs a high-resolution PNG.
"""
import graphviz

dot = graphviz.Digraph(
    "AI Job Search Copilot — Agent Architecture",
    format="png",
    engine="dot",
)
dot.attr(
    rankdir="TB",
    bgcolor="#0a0e1a",
    fontname="Helvetica Neue",
    fontcolor="#e8edf8",
    pad="0.8",
    nodesep="0.7",
    ranksep="1.0",
    dpi="200",
    size="14,18",
)

# ── Styles ──
user_style = dict(shape="box", style="rounded,filled", fillcolor="#1a1f2e", color="#4fa3ff",
                   fontcolor="#e8edf8", fontname="Helvetica Neue Bold", fontsize="13", penwidth="2")
agent_style = dict(shape="box", style="rounded,filled", fillcolor="#1a1f35", color="#a78bfa",
                    fontcolor="#e8edf8", fontname="Helvetica Neue Bold", fontsize="12", penwidth="2")
tool_style = dict(shape="box", style="rounded,filled,dashed", fillcolor="#0f1520", color="#34d399",
                   fontcolor="#34d399", fontname="Helvetica Neue", fontsize="10", penwidth="1.5")
db_style = dict(shape="cylinder", style="filled", fillcolor="#1a1520", color="#fbbf24",
                 fontcolor="#fbbf24", fontname="Helvetica Neue Bold", fontsize="11", penwidth="2")
pipeline_style = dict(shape="box", style="rounded,filled,bold", fillcolor="#151a2a", color="#00d4ff",
                       fontcolor="#00d4ff", fontname="Helvetica Neue Bold", fontsize="13", penwidth="2.5")
edge_main = dict(color="#4fa3ff", penwidth="2", fontcolor="#a78bfa", fontname="Helvetica Neue", fontsize="9")
edge_tool = dict(color="#34d399:white:34d399", style="dashed", penwidth="1.2", fontcolor="#34d399",
                  fontname="Helvetica Neue", fontsize="8")
edge_data = dict(color="#fbbf24", style="dashed", penwidth="1.5", fontcolor="#fbbf24",
                  fontname="Helvetica Neue", fontsize="8")

# ── Title ──
dot.attr(label=r"\n\nAI Job Search Copilot — Multi-Agent Architecture\n",
         labelloc="t", fontsize="20", fontcolor="#e8edf8", fontname="Helvetica Neue Bold")

# ═══════════════════════════════════════════
# USER LAYER
# ═══════════════════════════════════════════
with dot.subgraph(name="cluster_user") as c:
    c.attr(label="User Layer", style="rounded,dashed", color="#4fa3ff",
           fontcolor="#4fa3ff", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("user", "User\n(Browser)", **user_style)
    c.node("frontend", "Frontend\n(Single-Page HTML)", **{**user_style, "fillcolor": "#121830"})

# ═══════════════════════════════════════════
# API LAYER
# ═══════════════════════════════════════════
with dot.subgraph(name="cluster_api") as c:
    c.attr(label="API Layer  (FastAPI)", style="rounded,dashed", color="#00d4ff",
           fontcolor="#00d4ff", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("auth_api", "Auth Router\n/api/auth/*\n(Register, Login,\nGoogle OAuth)", **{**tool_style, "color": "#00d4ff", "fontcolor": "#00d4ff"})
    c.node("scan_api", "Scan Router\n/api/scan/*", **{**tool_style, "color": "#00d4ff", "fontcolor": "#00d4ff"})
    c.node("tracker_api", "Tracker Router\n/api/applications/*", **{**tool_style, "color": "#00d4ff", "fontcolor": "#00d4ff"})
    c.node("resume_api", "Resume Router\n/api/resume/*", **{**tool_style, "color": "#00d4ff", "fontcolor": "#00d4ff"})

# ═══════════════════════════════════════════
# PIPELINE LAYER
# ═══════════════════════════════════════════
with dot.subgraph(name="cluster_pipelines") as c:
    c.attr(label="Pipeline Orchestrators", style="rounded,dashed", color="#00d4ff",
           fontcolor="#00d4ff", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("email_pipe", "Email Pipeline\n(Intake → Classify → Track)", **pipeline_style)
    c.node("resume_pipe", "Resume Pipeline\n(Revise → Critic)", **pipeline_style)

# ═══════════════════════════════════════════
# AGENT LAYER — EMAIL PIPELINE
# ═══════════════════════════════════════════
with dot.subgraph(name="cluster_email_agents") as c:
    c.attr(label="Email Pipeline Agents", style="rounded,dashed", color="#a78bfa",
           fontcolor="#a78bfa", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("agent1", "Agent 1: Gmail Intake\n(gmail_intake.py)\n─────────────────\nFetches job emails from\nuser's Gmail via OAuth\n─────────────────\nOutput: List[EmailData]", **agent_style)
    c.node("agent2", "Agent 2: Email Classifier\n(email_classifier.py)\n─────────────────\nLLM: gpt-4o-mini\nBatch size: 5 emails\n─────────────────\nOutput: ClassificationBatch", **agent_style)
    c.node("agent3", "Agent 3: Tracker Updater\n(tracker_updater.py)\n─────────────────\nDeterministic stage logic\nCreate / Update / Skip\n─────────────────\nOutput: TrackerUpdateResult", **agent_style)

# ═══════════════════════════════════════════
# AGENT LAYER — RESUME PIPELINE
# ═══════════════════════════════════════════
with dot.subgraph(name="cluster_resume_agents") as c:
    c.attr(label="Resume Pipeline Agents", style="rounded,dashed", color="#a78bfa",
           fontcolor="#a78bfa", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("agent4", "Agent 4: Resume Reviser\n(resume_reviser.py)\n─────────────────\nLLM: gpt-4o (default)\nKeyword match + bullets\n─────────────────\nOutput: ResumeRevisionResult", **agent_style)
    c.node("agent5", "Agent 5: Critic\n(critic.py)\n─────────────────\nLLM: gpt-4o (default)\nQuality review & flags\n─────────────────\nOutput: CriticVerdict", **agent_style)

# ═══════════════════════════════════════════
# EXTERNAL SERVICES & DATA
# ═══════════════════════════════════════════
with dot.subgraph(name="cluster_external") as c:
    c.attr(label="External Services", style="rounded,dashed", color="#34d399",
           fontcolor="#34d399", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("gmail_api", "Gmail API\n(OAuth 2.0)", **tool_style)
    c.node("openai_api", "OpenAI API\n(gpt-4o-mini / gpt-4o)", **tool_style)
    c.node("google_oauth", "Google OAuth 2.0\n(Sign-In + Consent)", **tool_style)

with dot.subgraph(name="cluster_data") as c:
    c.attr(label="Data Layer", style="rounded,dashed", color="#fbbf24",
           fontcolor="#fbbf24", fontsize="12", fontname="Helvetica Neue Bold")
    c.node("db", "SQLite Database\n(copilot.db)\n──────────\nUsers | Emails\nApplications\nResumeSessions", **db_style)
    c.node("scheduler", "APScheduler\n(24h interval)", **{**tool_style, "color": "#fbbf24", "fontcolor": "#fbbf24"})

# ═══════════════════════════════════════════
# EDGES — User flow
# ═══════════════════════════════════════════
dot.edge("user", "frontend", label="  interacts", **edge_main)
dot.edge("frontend", "auth_api", label="  login/register\n  Google Sign-In", **edge_main)
dot.edge("frontend", "scan_api", label="  trigger scan", **edge_main)
dot.edge("frontend", "tracker_api", label="  CRUD apps", **edge_main)
dot.edge("frontend", "resume_api", label="  analyze resume", **edge_main)

# ═══════════════════════════════════════════
# EDGES — API → Pipelines
# ═══════════════════════════════════════════
dot.edge("scan_api", "email_pipe", label="  POST /scan/run", **edge_main)
dot.edge("resume_api", "resume_pipe", label="  POST /resume/analyze", **edge_main)
dot.edge("scheduler", "email_pipe", label="  auto-trigger\n  (all users)", **edge_data)

# ═══════════════════════════════════════════
# EDGES — Pipeline → Agents (sequential)
# ═══════════════════════════════════════════
dot.edge("email_pipe", "agent1", label="  Step 1", color="#a78bfa", penwidth="2.5",
         fontcolor="#a78bfa", fontname="Helvetica Neue Bold", fontsize="10")
dot.edge("agent1", "agent2", label="  List[EmailData]", color="#a78bfa", penwidth="2.5",
         fontcolor="#e8edf8", fontname="Helvetica Neue", fontsize="9")
dot.edge("agent2", "agent3", label="  List[ClassificationResult]", color="#a78bfa", penwidth="2.5",
         fontcolor="#e8edf8", fontname="Helvetica Neue", fontsize="9")
dot.edge("resume_pipe", "agent4", label="  resume + JD text", color="#a78bfa", penwidth="2.5",
         fontcolor="#e8edf8", fontname="Helvetica Neue", fontsize="9")
dot.edge("agent4", "agent5", label="  ResumeRevisionResult\n  (optional review)", color="#a78bfa",
         penwidth="2", style="dashed", fontcolor="#e8edf8", fontname="Helvetica Neue", fontsize="9")

# ═══════════════════════════════════════════
# EDGES — Agents → External APIs
# ═══════════════════════════════════════════
dot.edge("agent1", "gmail_api", label="  fetch emails", **edge_tool)
dot.edge("agent2", "openai_api", label="  classify\n  (batches of 5)", **edge_tool)
dot.edge("agent4", "openai_api", label="  revise resume", **edge_tool)
dot.edge("agent5", "openai_api", label="  review quality", **edge_tool)
dot.edge("auth_api", "google_oauth", label="  OAuth flow", **edge_tool)

# ═══════════════════════════════════════════
# EDGES — Agents / API → Database
# ═══════════════════════════════════════════
dot.edge("agent1", "db", label="  store emails", **edge_data)
dot.edge("agent2", "db", label="  update classifications", **edge_data)
dot.edge("agent3", "db", label="  create/update\n  applications", **edge_data)
dot.edge("auth_api", "db", label="  users + tokens", **edge_data)
dot.edge("resume_pipe", "db", label="  store session", **edge_data)

# ═══════════════════════════════════════════
# RENDER
# ═══════════════════════════════════════════
output_path = dot.render(
    filename="agent_architecture",
    directory="/Users/chidubemonwuchuluba/Desktop/learning agentic ai/multi-agent-debate/job-search-copilot/docs",
    cleanup=True,
)
print(f"Diagram saved to: {output_path}")
