import sqlite3


FEVER_FILE = "../data/fever/fever_metadata.db"
EDMO_FILE = "../data/edmo/edmo_metadata.db"
CLAIM_REVIEW_FILE = "../data/claim_review/claim_review_metadata.db"

def create_fever_db():
    with sqlite3.connect(FEVER_FILE) as conn:
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS fever_metadata (id INTEGER PRIMARY KEY, verdict TEXT, claim TEXT, evidence TEXT, source_dataset TEXT)")

def create_edmo_db():
    with sqlite3.connect(EDMO_FILE) as conn:
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS edmo_metadata (id INTEGER PRIMARY KEY, verdict TEXT, claim TEXT, summary TEXT, URL TEXT, source_dataset TEXT)")

def create_claim_review_db():
    with sqlite3.connect(CLAIM_REVIEW_FILE) as conn:
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS claim_review_metadata (
                id INTEGER PRIMARY KEY,
                verdict TEXT,
                claim TEXT,
                URL TEXT,
                fact_checker TEXT,
                source_dataset TEXT
            )
            """
        )

if __name__ == '__main__':
    create_claim_review_db()