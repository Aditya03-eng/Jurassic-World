from flask import current_app, g
import mysql.connector
from mysql.connector import Error


class DatabaseConnectionError(RuntimeError):
    """Raised when the application cannot connect to MySQL."""


def get_db():
    """Return a request-scoped MySQL connection to jurassic_world_db."""
    if "db" not in g:
        try:
            g.db = mysql.connector.connect(
                host=current_app.config["DB_HOST"],
                port=current_app.config["DB_PORT"],
                user=current_app.config["DB_USER"],
                password=current_app.config["DB_PASSWORD"],
                database=current_app.config["DB_NAME"],
                autocommit=False,
            )
        except Error as exc:
            raise DatabaseConnectionError(format_db_error(exc)) from exc
    return g.db


def close_db(exception=None):
    """Close the request-scoped MySQL connection at the end of a request."""
    db = g.pop("db", None)
    if db is not None and db.is_connected():
        db.close()


def init_db(app):
    """Register database teardown hook with the Flask app."""
    app.teardown_appcontext(close_db)


def query_all(sql, params=None):
    """Execute a parameterized SELECT query and return all rows as dicts."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        return cursor.fetchall()
    finally:
        cursor.close()


def query_one(sql, params=None):
    """Execute a parameterized SELECT query and return a single row or None."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        return cursor.fetchone()
    finally:
        cursor.close()


def execute_write(sql, params=None):
    """Execute a parameterized INSERT/UPDATE/DELETE inside a transaction.

    Rolls back automatically on error so partial writes never persist.
    """
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(sql, params or ())
        conn.commit()
        return {"lastrowid": cursor.lastrowid, "rowcount": cursor.rowcount}
    except Error:
        conn.rollback()
        raise
    finally:
        cursor.close()


def check_connection():
    """Return (True, db_name) if MySQL is reachable, else (False, error_message)."""
    try:
        row = query_one("SELECT DATABASE() AS db_name")
        return True, row["db_name"]
    except Exception as exc:
        return False, str(exc)


def format_db_error(exc):
    """Translate MySQL error codes into clear, user-friendly messages."""
    errno = getattr(exc, "errno", None)
    msg = str(exc)

    if errno == 1045:
        return "MySQL authentication failed. Check DB_USER and DB_PASSWORD in your .env file."
    if errno == 1049:
        return "Database 'jurassic_world_db' was not found on the MySQL server."
    if errno in (2002, 2003, 2005):
        return "Cannot reach MySQL server. Ensure MySQL is running and DB_HOST/DB_PORT in .env are correct."
    if errno == 1062:
        return "Duplicate entry: a record with this unique value (such as email or scientific name) already exists."
    if errno in (1217, 1451):
        return "Cannot delete or update this record because other records in the database reference it (Foreign Key constraint)."
    if errno in (1216, 1452):
        return "Invalid reference selected: the linked parent record does not exist (Foreign Key constraint)."
    if errno == 3819:
        return f"Database validation failed (CHECK constraint violated): {msg}"
    return f"Database error: {msg}"
