"""DB helpers using SQLAlchemy.
Defaults to a local SQLite DB at data/sample.db for easy local runs.
"""
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
load_dotenv()
def get_db_url():
    # If user set explicit SQLITE_DB path, use it
    sqlite_path = os.getenv("SQLITE_DB_PATH")
    driver = os.getenv("DB_DRIVER", "").lower()
    if sqlite_path:
        # ensure absolute path
        sqlite_path = os.path.abspath(sqlite_path)
        return f"sqlite:///{sqlite_path}"
    if driver == "sqlite" or driver == "":
        # default sqlite path
        dbfile = os.getenv("SQLITE_DB_PATH", "data/sample.db")
        dbfile = os.path.abspath(dbfile)
        return f"sqlite:///{dbfile}"
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASS", "postgres")
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    db = os.getenv("DB_NAME", "phonepe_pulse")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"
_engine = None
def get_engine(echo=False):
    global _engine
    if _engine is None:
        url = get_db_url()
        _engine = create_engine(url, echo=echo, future=True)
    return _engine
def execute_sql(sql: str, params: dict = None):
    engine = get_engine()
    with engine.begin() as conn:
        return conn.execute(text(sql), params or {})
