"""
database.py - community report store (objective O4) using SQLite.

Rules that keep it fair:
  * Reporters are stored only as a salted hash (never an IP or a name).
  * One report per reporter per scheme per type (de-duplication).
  * At most 5 reports per reporter per day (rate limit).
  * Older reports count less: weight = 0.5 ** (age_in_days / 90)  (time decay).
  * A scheme needs 3 different reporters before reports add much to the risk index.
  * Anyone can send an appeal / correction request, which is saved for review.
"""
import hashlib
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta

DB_PATH = os.environ.get("TRUSTCURVE_DB", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "trustcurve.db"))

REPORT_TYPES = {
    "payout_received": "I received a payout",
    "bigger_deposit": "I was asked for a much bigger deposit",
    "withdrawal_blocked": "My withdrawal was blocked",
    "fee_demanded": "A tax / clearance / security fee was demanded",
    "went_offline": "They went offline / group deleted",
}
MAX_REPORTS_PER_DAY = 5
HALF_LIFE_DAYS = 90


@contextmanager
def _conn():
    """Open a connection, commit on success, and always close it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init():
    """Create tables if they do not exist yet."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity_key TEXT NOT NULL,
            entity_name TEXT NOT NULL,
            report_type TEXT NOT NULL,
            report_date TEXT NOT NULL,
            note TEXT,
            reporter_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE (entity_key, report_type, reporter_hash)
        );
        CREATE TABLE IF NOT EXISTS appeals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity_name TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'open'
        );
        """)
        if not c.execute("SELECT 1 FROM meta WHERE key='salt'").fetchone():
            c.execute("INSERT INTO meta VALUES ('salt', ?)", (secrets.token_hex(16),))


def hash_reporter(identifier):
    """Salted hash so the raw identifier (e.g. IP address) is never stored."""
    with _conn() as c:
        salt = c.execute("SELECT value FROM meta WHERE key='salt'").fetchone()["value"]
    return hashlib.sha256((salt + str(identifier)).encode()).hexdigest()[:16]


def add_report(entity_key, entity_name, report_type, report_date, note, reporter_hash, today=None):
    """Returns (ok, message)."""
    today = today or date.today()
    if report_type not in REPORT_TYPES:
        return False, "Please choose what happened."
    try:
        d = datetime.strptime(report_date, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return False, "Please enter a valid date."
    if d > today:
        return False, "The date cannot be in the future."
    if (today - d).days > 365 * 5:
        return False, "That date is too old."
    if not entity_key or len(entity_name.strip()) < 3:
        return False, "Please enter the scheme name (at least 3 characters)."
    note = (note or "").strip()[:300]
    with _conn() as c:
        day_start = today.isoformat()
        n = c.execute("SELECT COUNT(*) FROM reports WHERE reporter_hash=? AND substr(created_at,1,10)=?",
                      (reporter_hash, day_start)).fetchone()[0]
        if n >= MAX_REPORTS_PER_DAY:
            return False, "Daily report limit reached. Please try again tomorrow."
        try:
            c.execute("INSERT INTO reports (entity_key, entity_name, report_type, report_date, note, reporter_hash, created_at)"
                      " VALUES (?,?,?,?,?,?,?)",
                      (entity_key, entity_name.strip()[:80], report_type, report_date, note, reporter_hash,
                       datetime.now().isoformat(timespec="seconds")))
        except sqlite3.IntegrityError:
            return False, "You already sent this type of report for this scheme."
    return True, "Thank you. Your report was saved anonymously."


def weight(report_date, today=None):
    today = today or date.today()
    age = max(0, (today - datetime.strptime(report_date, "%Y-%m-%d").date()).days)
    return 0.5 ** (age / HALF_LIFE_DAYS)


def entity_summary(entity_key, today=None):
    """Counts distinct reporters and a time-decayed score for one scheme."""
    today = today or date.today()
    out = {"distinct": 0, "weighted": 0.0, "latest": None, "by_type": {}}
    if not entity_key:
        return out
    with _conn() as c:
        rows = c.execute("SELECT * FROM reports WHERE entity_key=?", (entity_key,)).fetchall()
    best = {}  # best (most recent) weight per reporter, so one person cannot count twice
    for r in rows:
        w = weight(r["report_date"], today)
        best[r["reporter_hash"]] = max(best.get(r["reporter_hash"], 0), w)
        out["by_type"][r["report_type"]] = out["by_type"].get(r["report_type"], 0) + 1
        if out["latest"] is None or r["report_date"] > out["latest"]:
            out["latest"] = r["report_date"]
    out["distinct"] = len(best)
    out["weighted"] = round(sum(best.values()), 2)
    return out


def list_reports(entity_key=None, limit=50, today=None):
    today = today or date.today()
    with _conn() as c:
        if entity_key:
            rows = c.execute("SELECT * FROM reports WHERE entity_key=? ORDER BY report_date DESC LIMIT ?",
                             (entity_key, limit)).fetchall()
        else:
            rows = c.execute("SELECT * FROM reports ORDER BY report_date DESC LIMIT ?", (limit,)).fetchall()
    return [{"entity_name": r["entity_name"], "type": r["report_type"],
             "type_label": REPORT_TYPES[r["report_type"]], "date": r["report_date"],
             "note": r["note"], "weight": round(weight(r["report_date"], today), 2)} for r in rows]


def add_appeal(entity_name, message):
    entity_name, message = (entity_name or "").strip()[:80], (message or "").strip()[:600]
    if len(entity_name) < 3 or len(message) < 10:
        return False, "Please enter the scheme name and a short message (at least 10 characters)."
    with _conn() as c:
        c.execute("INSERT INTO appeals (entity_name, message, created_at) VALUES (?,?,?)",
                  (entity_name, message, datetime.now().isoformat(timespec="seconds")))
    return True, "Your correction request was saved for review."
