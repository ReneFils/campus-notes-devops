import os
import psycopg
from flask import Flask, render_template, request, redirect, url_for, abort
from psycopg.rows import dict_row

app = Flask(__name__)


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
        row_factory=dict_row,
    )


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                title VARCHAR(120) NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP NOT NULL
            )
        """)


@app.get("/")
def index():
    with get_connection() as conn:
        notes = conn.execute(
            "SELECT id, title, content, created_at FROM notes ORDER BY id DESC"
        ).fetchall()
    return render_template("index.html", notes=notes)


@app.post("/notes")
def add_note():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if not title or not content or len(title) > 120 or len(content) > 5000:
        abort(400, "Enter a title (1–120 characters) and note (1–5000 characters).")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO notes (title, content) VALUES (%s, %s)",
            (title, content),
        )
    return redirect(url_for("index"))


@app.post("/notes/<int:note_id>/delete")
def delete_note(note_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    return redirect(url_for("index"))


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except psycopg.Error:
        return {"status": "unhealthy", "database": "unavailable"}, 503


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
