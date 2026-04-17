import sqlite3
import os

DB_PATH = os.path.join(os.path.expanduser("~"), ".doit_tasks.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quadrant INTEGER NOT NULL DEFAULT 0,
            text TEXT NOT NULL,
            checked INTEGER NOT NULL DEFAULT 0,
            note TEXT DEFAULT '',
            sort_order INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def load_tasks():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, quadrant, text, checked, note, sort_order FROM tasks ORDER BY quadrant, sort_order"
    ).fetchall()
    conn.close()
    return rows


def add_task(quadrant, text, sort_order):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO tasks (quadrant, text, sort_order) VALUES (?, ?, ?)",
        (quadrant, text, sort_order),
    )
    task_id = cur.lastrowid
    conn.commit()
    conn.close()
    return task_id


def update_task(task_id, **kwargs):
    conn = get_connection()
    for key, value in kwargs.items():
        conn.execute(f"UPDATE tasks SET {key} = ? WHERE id = ?", (value, task_id))
    conn.commit()
    conn.close()


def delete_task(task_id):
    conn = get_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()


def save_all_tasks(tasks_data):
    """Save all tasks at once. tasks_data is a list of (id, quadrant, text, checked, note, sort_order)."""
    conn = get_connection()
    conn.execute("DELETE FROM tasks")
    for task in tasks_data:
        conn.execute(
            "INSERT INTO tasks (id, quadrant, text, checked, note, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
            task,
        )
    conn.commit()
    conn.close()
