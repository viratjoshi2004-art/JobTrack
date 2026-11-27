"""SQLite helpers for the JobTrack application database."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path


DB_PATH = Path(__file__).with_name("jobs.db")


@contextmanager
def _get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db():
    """Create the applications table if it does not already exist."""
    with _get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL,
                applied_date TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT ''
            )
            """
        )


def add_job(company, role, status, applied_date, notes=""):
    """Add an application and return its database ID."""
    with _get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO applications (company, role, status, applied_date, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (company, role, status, applied_date, notes),
        )
        return cursor.lastrowid


def get_all_jobs(status_filter=None, search_filter=None):
    """Return applications filtered by status and/or matching search text."""
    conditions = []
    parameters = []

    if status_filter is not None:
        conditions.append("status = ?")
        parameters.append(status_filter)

    if search_filter is not None:
        escaped_search = (
            search_filter.replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
        search_pattern = f"%{escaped_search}%"
        conditions.append(
            "(company LIKE ? ESCAPE '\\' "
            "OR role LIKE ? ESCAPE '\\' "
            "OR notes LIKE ? ESCAPE '\\')"
        )
        parameters.extend([search_pattern] * 3)

    query = "SELECT * FROM applications"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY id"

    with _get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()
        return [dict(row) for row in rows]


def get_stats():
    """Return the total application count and counts grouped by status."""
    with _get_connection() as connection:
        total = connection.execute(
            "SELECT COUNT(*) FROM applications"
        ).fetchone()[0]
        rows = connection.execute(
            """
            SELECT status, COUNT(*) AS count
            FROM applications
            GROUP BY status
            ORDER BY status
            """
        ).fetchall()
        return {
            "total": total,
            "by_status": {row["status"]: row["count"] for row in rows},
        }


def update_status(job_id, new_status):
    """Update an application's status; return whether a row was updated."""
    with _get_connection() as connection:
        cursor = connection.execute(
            "UPDATE applications SET status = ? WHERE id = ?",
            (new_status, job_id),
        )
        return cursor.rowcount > 0


def delete_job(job_id):
    """Delete an application; return whether a row was deleted."""
    with _get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM applications WHERE id = ?",
            (job_id,),
        )
        return cursor.rowcount > 0
