
import sqlite3

DB_NAME = "agent.db"


def connect():
    return sqlite3.connect(DB_NAME)


def setup_database():
    db = connect()
    cursor = db.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pending_actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT,
        action TEXT,
        action_input TEXT,
        full_state TEXT,
        status TEXT DEFAULT 'pending',
        reviewer TEXT,
        reviewed_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agent_runs (
        run_id TEXT PRIMARY KEY,
        goal TEXT,
        status TEXT,
        steps INTEGER,
        tokens INTEGER,
        created_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agent_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT,
        created_at TEXT,
        thought TEXT,
        action TEXT,
        action_input TEXT,
        observation TEXT,
        tokens INTEGER,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS guard_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_id TEXT,
        decision TEXT,
        reason TEXT,
        reviewer TEXT,
        created_at TEXT
    )
    """)

    db.commit()
    db.close()


if __name__ == "__main__":
    setup_database()
    print("Database created successfully!")
