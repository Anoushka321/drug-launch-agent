import sqlite3

DB_PATH = "drug_intel.db"

def get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS fda_approvals (
            id TEXT PRIMARY KEY,
            brand_name TEXT,
            generic_name TEXT,
            sponsor TEXT,
            approval_date TEXT,
            indication TEXT,
            action_type TEXT,
            fetched_at TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS clinical_trials (
            nct_id TEXT PRIMARY KEY,
            title TEXT,
            status TEXT,
            phase TEXT,
            condition TEXT,
            sponsor TEXT,
            start_date TEXT,
            primary_completion TEXT,
            fetched_at TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS news_items (
            id TEXT PRIMARY KEY,
            title TEXT,
            source TEXT,
            url TEXT,
            summary TEXT,
            published TEXT,
            fetched_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def query_db(sql: str) -> list:
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql).fetchall()
    conn.close()
    return [dict(r) for r in rows]
