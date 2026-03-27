from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from database import init_db
from routers import scan, tracker, resume, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    # Import and start scheduler
    from scheduler import start_scheduler
    scheduler = start_scheduler()
    yield
    # Shutdown
    scheduler.shutdown()


app = FastAPI(title="AI Job Search Copilot", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(scan.router, prefix="/api/scan", tags=["scan"])
app.include_router(tracker.router, prefix="/api/applications", tags=["applications"])
app.include_router(resume.router, prefix="/api/resume", tags=["resume"])


FRONTEND_HTML = Path(__file__).resolve().parent.parent / "frontend" / "ai-career-copilot 2.html"


@app.get("/", response_class=HTMLResponse)
def root():
    """Serve the frontend HTML."""
    if FRONTEND_HTML.exists():
        return HTMLResponse(content=FRONTEND_HTML.read_text(encoding="utf-8"))
    return HTMLResponse(content="<h1>AI Job Search Copilot API</h1><p>Frontend not found.</p>")
