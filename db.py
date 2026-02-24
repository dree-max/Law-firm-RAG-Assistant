import os
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = os.environ.get("DATABASE_URL")


def get_conn():
    return psycopg2.connect(DATABASE_URL)


def create_conversation():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO conversations DEFAULT VALUES RETURNING id")
            conv_id = cur.fetchone()[0]
            conn.commit()
            return conv_id
    finally:
        conn.close()


def add_message(conversation_id, role, content):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s)",
                (conversation_id, role, content),
            )
            conn.commit()
    finally:
        conn.close()


def get_messages(conversation_id, limit=50):
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT role, content, created_at FROM messages WHERE conversation_id = %s ORDER BY created_at ASC LIMIT %s",
                (conversation_id, limit),
            )
            return cur.fetchall()
    finally:
        conn.close()


def get_conversations():
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """SELECT c.id, c.created_at,
                   (SELECT content FROM messages WHERE conversation_id = c.id ORDER BY created_at ASC LIMIT 1) as first_message,
                   (SELECT COUNT(*) FROM messages WHERE conversation_id = c.id) as message_count
                   FROM conversations c ORDER BY c.created_at DESC LIMIT 50"""
            )
            return cur.fetchall()
    finally:
        conn.close()


def delete_conversation(conversation_id):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM conversations WHERE id = %s", (conversation_id,))
            conn.commit()
    finally:
        conn.close()
