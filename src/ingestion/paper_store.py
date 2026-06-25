import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS papers (
    arxiv_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    abstract TEXT NOT NULL,
    pdf_url TEXT,
    status TEXT DEFAULT 'pending'
);
"""


def create_database(db_path: str) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.execute(SCHEMA)
    conn.commit()
    conn.close()

def insert_paper(db_path: str, arxiv_id: str, title: str, abstract: str, pdf_url: str) -> None:
    """Insert one paper's metadata into the table."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        "INSERT INTO papers (arxiv_id, title, abstract, pdf_url) VALUES (?, ?, ?, ?)",
        (arxiv_id, title, abstract, pdf_url),
    )
    conn.commit()
    conn.close()

def get_pending_papers(db_path: str) -> list[tuple[str, str]]:
    """Return (arxiv_id, pdf_url) for every paper not yet downloaded."""
    conn = sqlite3.connect(db_path)
    cursor = conn.execute("SELECT arxiv_id, pdf_url FROM papers WHERE status = 'pending'")
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_status(db_path: str, arxiv_id: str, new_status: str) -> None:
    """Update one paper's status (e.g. after successfully downloading it)."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        "UPDATE papers SET status = ? WHERE arxiv_id = ?",
        (new_status, arxiv_id),
    )
    conn.commit()
    conn.close()