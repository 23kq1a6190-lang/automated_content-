import threading
from database import mark_due_posts

_started = False
_lock = threading.Lock()

def start_scheduler():
    """Start a lightweight in-app timer. It runs only while the Streamlit process is alive."""
    global _started
    with _lock:
        if _started:
            return
        try:
            from apscheduler.schedulers.background import BackgroundScheduler
            scheduler = BackgroundScheduler(daemon=True)
            scheduler.add_job(mark_due_posts, "interval", seconds=30, id="due_posts", replace_existing=True)
            scheduler.start()
            # Keep a reference so the scheduler is not garbage-collected.
            start_scheduler.scheduler = scheduler
            _started = True
        except Exception:
            # The app remains usable; install APScheduler to enable automatic status processing.
            _started = True
