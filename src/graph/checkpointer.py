import sqlite3
from contextlib import contextmanager
from langgraph.checkpoint.sqlite import SqliteSaver
from src.config.settings import settings

@contextmanager
def get_sqlite_checkpointer():
    """Context manager to initialize and provide a thread-safe SqliteSaver checkpointer."""
    db_path = settings.CHECKPOINT_DB_PATH
    conn = sqlite3.connect(db_path, check_same_thread=False)
    try:
        saver = SqliteSaver(conn)
        yield saver
    finally:
        conn.close()

def get_simple_sqlite_checkpointer() -> SqliteSaver:
    """Returns a direct SqliteSaver instance using a single connection (suitable for short-lived workflows)."""
    db_path = settings.CHECKPOINT_DB_PATH
    conn = sqlite3.connect(db_path, check_same_thread=False)
    # The SqliteSaver will run DDL updates internally on connection if needed
    return SqliteSaver(conn)
