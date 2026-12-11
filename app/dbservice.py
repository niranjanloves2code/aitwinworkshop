import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def init_db() -> bool:
    """Creates the chat_logs table on startup if it doesn't exist."""
    if not DATABASE_URL:
        print("Warning: DATABASE_URL not set. Skipping PostgreSQL setup.")
        return False
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS chat_logs (
                        id SERIAL PRIMARY KEY,
                        recruiter_name TEXT NOT NULL,
                        question TEXT NOT NULL,
                        answer TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
            conn.commit()
        print("PostgreSQL: chat_logs table ready.")
        return True
    except Exception as e:
        print(f"PostgreSQL Init Warning: {e}")
        return False

def log_interaction(recruiter_name: str, question: str, answer: str) -> bool:
    """Saves a recruiter Q&A pair to PostgreSQL."""
    if not DATABASE_URL:
        return False
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO chat_logs (recruiter_name, question, answer) VALUES (%s, %s, %s);",
                    (recruiter_name, question, answer)
                )
            conn.commit()
        return True
    except Exception as e:
        print(f"PostgreSQL Insert Warning: {e}")
        return False

def get_recent_logs(limit: int = 10) -> list[dict]:
    """Fetches recent recruiter questions for analytics."""
    if not DATABASE_URL:
        return []
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, recruiter_name, question, answer, created_at FROM chat_logs ORDER BY created_at DESC LIMIT %s;",
                    (limit,)
                )
                rows = cur.fetchall()
                return [
                    {
                        "id": r[0],
                        "recruiter_name": r[1],
                        "question": r[2],
                        "answer": r[3],
                        "created_at": str(r[4])
                    }
                    for r in rows
                ]
    except Exception as e:
        print(f"PostgreSQL Fetch Warning: {e}")
        return []