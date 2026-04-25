import sqlite3
import hashlib
from datetime import datetime, timedelta
from config import DB_RETENTION_DAYS

DB_PATH = "news_bot.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS published_articles (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            url_hash     TEXT UNIQUE NOT NULL,
            title        TEXT,
            source       TEXT,
            published_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    print("[DB] قاعدة البيانات جاهزة ✅")


def _hash(url: str) -> str:
    return hashlib.md5(url.encode()).hexdigest()


def is_published(url: str) -> bool:
    conn = get_conn()
    row = conn.execute(
        "SELECT 1 FROM published_articles WHERE url_hash = ?", (_hash(url),)
    ).fetchone()
    conn.close()
    return row is not None


def mark_published(url: str, title: str, source: str):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO published_articles (url_hash, title, source) VALUES (?, ?, ?)",
            (_hash(url), title, source),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    finally:
        conn.close()


def get_recent_titles(hours: int = 24) -> list[str]:
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    conn = get_conn()
    rows = conn.execute(
        "SELECT title FROM published_articles WHERE published_at >= ?",
        (cutoff.isoformat(),),
    ).fetchall()
    conn.close()
    return [r["title"] for r in rows if r["title"]]


def cleanup_old_records():
    conn = get_conn()
    conn.execute(
        "DELETE FROM published_articles WHERE published_at < datetime('now', ?)",
        (f"-{DB_RETENTION_DAYS} days",),
    )
    conn.commit()
    conn.close()
    print("[DB] تنظيف السجلات القديمة ✅")
