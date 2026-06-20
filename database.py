import sqlite3
from contextlib import contextmanager

DATABASE = "briefing.db"


@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                industry TEXT NOT NULL,
                event_date TEXT NOT NULL,
                url TEXT,
                memo TEXT,
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS internships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                FOREIGN KEY (company_id) REFERENCES companies (id) ON DELETE CASCADE
            )
        """)


def get_all_companies(sort_by="event_date"):
    sort_columns = {
        "event_date": "event_date DESC, name ASC",
        "name": "name ASC",
        "industry": "industry ASC, name ASC",
    }
    order_clause = sort_columns.get(sort_by, sort_columns["event_date"])

    with get_db() as conn:
        companies = conn.execute(
            f"SELECT * FROM companies ORDER BY {order_clause}"
        ).fetchall()

        result = []
        for company in companies:
            internships = conn.execute(
                "SELECT * FROM internships WHERE company_id = ? ORDER BY id",
                (company["id"],),
            ).fetchall()
            company_dict = dict(company)
            company_dict["internships"] = [dict(i) for i in internships]
            result.append(company_dict)
        return result


def get_company(company_id):
    with get_db() as conn:
        company = conn.execute(
            "SELECT * FROM companies WHERE id = ?", (company_id,)
        ).fetchone()
        if company is None:
            return None
        internships = conn.execute(
            "SELECT * FROM internships WHERE company_id = ? ORDER BY id",
            (company_id,),
        ).fetchall()
        company_dict = dict(company)
        company_dict["internships"] = [dict(i) for i in internships]
        return company_dict


def create_company(name, industry, event_date, url, memo, internship_descriptions):
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO companies (name, industry, event_date, url, memo)
               VALUES (?, ?, ?, ?, ?)""",
            (name, industry, event_date, url, memo),
        )
        company_id = cursor.lastrowid
        for desc in internship_descriptions:
            if desc.strip():
                conn.execute(
                    "INSERT INTO internships (company_id, description) VALUES (?, ?)",
                    (company_id, desc.strip()),
                )
        return company_id


def update_company(company_id, name, industry, event_date, url, memo, internship_descriptions):
    with get_db() as conn:
        conn.execute(
            """UPDATE companies
               SET name = ?, industry = ?, event_date = ?, url = ?, memo = ?
               WHERE id = ?""",
            (name, industry, event_date, url, memo, company_id),
        )
        conn.execute("DELETE FROM internships WHERE company_id = ?", (company_id,))
        for desc in internship_descriptions:
            if desc.strip():
                conn.execute(
                    "INSERT INTO internships (company_id, description) VALUES (?, ?)",
                    (company_id, desc.strip()),
                )


def delete_company(company_id):
    with get_db() as conn:
        conn.execute("DELETE FROM companies WHERE id = ?", (company_id,))


def get_stats():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) as c FROM companies").fetchone()["c"]
        industries = conn.execute(
            "SELECT COUNT(DISTINCT industry) as c FROM companies"
        ).fetchone()["c"]
        event_days = conn.execute(
            "SELECT COUNT(DISTINCT event_date) as c FROM companies"
        ).fetchone()["c"]
        with_internship = conn.execute(
            "SELECT COUNT(DISTINCT company_id) as c FROM internships"
        ).fetchone()["c"]
        return {
            "total": total,
            "industries": industries,
            "event_days": event_days,
            "with_internship": with_internship,
        }
