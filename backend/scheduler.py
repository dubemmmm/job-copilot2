from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from config import SCAN_INTERVAL_HOURS
import asyncio

last_run_time = None
scheduler_instance = None


def _run_pipeline_sync():
    """Synchronous wrapper to run the async email pipeline for all connected users."""
    global last_run_time
    from database import SessionLocal, User
    from pipelines.email_pipeline import run_email_pipeline

    db = SessionLocal()
    try:
        users = db.query(User).filter(User.gmail_connected == True).all()
        print(f"[Scheduler] Running scan for {len(users)} connected user(s)...")
        for user in users:
            try:
                asyncio.run(run_email_pipeline(db, user))
            except Exception as e:
                print(f"[Scheduler] Scan failed for {user.email}: {e}")
        last_run_time = datetime.utcnow()
    except Exception as e:
        print(f"Scheduled scan failed: {e}")
    finally:
        db.close()


def start_scheduler():
    global scheduler_instance
    scheduler_instance = BackgroundScheduler()
    scheduler_instance.add_job(
        _run_pipeline_sync,
        trigger=IntervalTrigger(hours=SCAN_INTERVAL_HOURS),
        id="email_scan",
        name="Daily Email Scan",
        replace_existing=True,
    )
    scheduler_instance.start()
    print(f"Scheduler started — scanning every {SCAN_INTERVAL_HOURS} hours")
    return scheduler_instance


def get_scan_status():
    job = scheduler_instance.get_job("email_scan") if scheduler_instance else None
    return {
        "last_run": last_run_time.isoformat() if last_run_time else None,
        "next_run": str(job.next_run_time) if job else None,
    }
