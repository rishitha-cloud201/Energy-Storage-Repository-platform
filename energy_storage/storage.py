import os
import json
import uuid
import psycopg


def save(result):
    url = os.getenv("DATABASE_URL")
    if not url:
        return None
    key = str(uuid.uuid4())
    with psycopg.connect(url) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS dispatch_runs (id uuid PRIMARY KEY, created_at timestamptz DEFAULT now(), result jsonb NOT NULL)")
        conn.execute("INSERT INTO dispatch_runs (id, result) VALUES (%s, %s::jsonb)", (key, json.dumps(result)))
    return key


def load(key):
    url = os.getenv("DATABASE_URL")
    if not url:
        return None
    with psycopg.connect(url) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS dispatch_runs (id uuid PRIMARY KEY, created_at timestamptz DEFAULT now(), result jsonb NOT NULL)")
        row = conn.execute("SELECT result FROM dispatch_runs WHERE id = %s", (key,)).fetchone()
    return row[0] if row else None
