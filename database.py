import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).with_name("thrivetrack.db")
HABITS = ["Follow a planned sleep routine", "Take study breaks", "Move or stretch", "Do a calming activity"]

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT,
            sleep_hours REAL, study_hours REAL, exercise_minutes INTEGER,
            stress_level INTEGER, screen_hours REAL, study_breaks INTEGER,
            mood_score INTEGER, deadline_pressure INTEGER,
            risk_level TEXT, wellness_score INTEGER, confidence REAL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS habits (
            day TEXT, habit TEXT, completed INTEGER,
            PRIMARY KEY(day, habit))""")

def save_assessment(data, result):
    with connect() as con:
        con.execute("""INSERT INTO assessments
        (created_at,sleep_hours,study_hours,exercise_minutes,stress_level,screen_hours,
         study_breaks,mood_score,deadline_pressure,risk_level,wellness_score,confidence)
         VALUES (datetime('now','localtime'),?,?,?,?,?,?,?,?,?,?,?)""",
         (data["sleep_hours"],data["study_hours"],data["exercise_minutes"],data["stress_level"],
          data["screen_hours"],data["study_breaks"],data["mood_score"],data["deadline_pressure"],
          result["risk_level"],result["wellness_score"],result["confidence"]))

def get_history():
    with connect() as con:
        rows = con.execute("SELECT * FROM assessments ORDER BY id DESC").fetchall()
        cols = [d[0] for d in con.execute("SELECT * FROM assessments LIMIT 0").description]
    return [dict(zip(cols,r)) for r in rows]

def get_habits():
    return HABITS

def mark_habit(day, habit, completed):
    with connect() as con:
        con.execute("INSERT INTO habits(day,habit,completed) VALUES(?,?,?) ON CONFLICT(day,habit) DO UPDATE SET completed=excluded.completed",
                    (day,habit,int(completed)))

def get_habit_log(day):
    with connect() as con:
        rows = con.execute("SELECT habit,completed FROM habits WHERE day=?",(day,)).fetchall()
    return dict(rows)

def get_streak():
    """Consecutive days with at least one completed habit, counting today or yesterday."""
    with connect() as con:
        rows = con.execute("SELECT DISTINCT day FROM habits WHERE completed=1 ORDER BY day DESC").fetchall()
    days = {r[0] for r in rows}
    cursor = date.today()
    if cursor.isoformat() not in days:
        cursor -= timedelta(days=1)
    streak = 0
    while cursor.isoformat() in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak
