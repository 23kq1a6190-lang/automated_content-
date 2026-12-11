import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "content_agent.db"

def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS content (
            content_id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT, platform TEXT, title TEXT, caption TEXT, body TEXT,
            hashtags TEXT, image_prompt TEXT, video_script TEXT, voice_script TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS schedules (
            post_id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_id INTEGER NOT NULL,
            schedule_date TEXT NOT NULL,
            mode TEXT DEFAULT 'simulation',
            status TEXT DEFAULT 'Scheduled',
            title TEXT,
            platform TEXT,
            FOREIGN KEY(content_id) REFERENCES content(content_id)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS analytics (
            analytics_id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL, views INTEGER DEFAULT 0, likes INTEGER DEFAULT 0,
            comments INTEGER DEFAULT 0, shares INTEGER DEFAULT 0,
            recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(post_id) REFERENCES schedules(post_id)
        )""")

def save_content(topic, platform, title, caption, body, hashtags, image_prompt, video_script, voice_script):
    with _connect() as conn:
        cur = conn.execute(
            """INSERT INTO content(topic,platform,title,caption,body,hashtags,image_prompt,video_script,voice_script)
            VALUES(?,?,?,?,?,?,?,?,?)""",
            (topic, platform, title, caption, body, hashtags, image_prompt, video_script, voice_script)
        )
        return cur.lastrowid

def list_content():
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM content ORDER BY content_id DESC").fetchall()
        return [dict(x) for x in rows]

def get_content(content_id):
    with _connect() as conn:
        row = conn.execute("SELECT * FROM content WHERE content_id=?", (content_id,)).fetchone()
        return dict(row) if row else None

def create_schedule(content_id, schedule_date, mode="simulation"):
    item = get_content(content_id)
    with _connect() as conn:
        conn.execute(
            "INSERT INTO schedules(content_id,schedule_date,mode,status,title,platform) VALUES(?,?,?,'Scheduled',?,?)",
            (content_id, schedule_date, mode, item["title"], item["platform"])
        )

def list_schedules():
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM schedules ORDER BY schedule_date DESC").fetchall()
        return [dict(x) for x in rows]

def update_schedule_status(post_id, status):
    with _connect() as conn:
        conn.execute("UPDATE schedules SET status=? WHERE post_id=?", (status, post_id))

def mark_due_posts():
    # Safe demo behaviour: marks due simulation posts as Published.
    # No social network is contacted by this function.
    from datetime import datetime
    now = datetime.now().isoformat(timespec="seconds")
    with _connect() as conn:
        conn.execute(
            """UPDATE schedules SET status='Published'
            WHERE status='Scheduled' AND mode='simulation' AND schedule_date <= ?""",
            (now,)
        )

def save_analytics(post_id, views, likes, comments, shares):
    with _connect() as conn:
        conn.execute(
            "INSERT INTO analytics(post_id,views,likes,comments,shares) VALUES(?,?,?,?,?)",
            (post_id, views, likes, comments, shares)
        )

def analytics_summary():
    with _connect() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(views),0) views, COALESCE(SUM(likes),0) likes, "
            "COALESCE(SUM(comments),0) comments, COALESCE(SUM(shares),0) shares FROM analytics"
        ).fetchone()
        return dict(row)

def list_analytics():
    with _connect() as conn:
        rows = conn.execute(
            """SELECT a.*, s.title, s.platform FROM analytics a
            LEFT JOIN schedules s ON s.post_id=a.post_id ORDER BY a.analytics_id DESC"""
        ).fetchall()
        return [dict(x) for x in rows]
