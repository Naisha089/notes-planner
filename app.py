import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)
app.config["DATABASE"] = Path(__file__).parent / "notes.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL DEFAULT 1,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    color TEXT NOT NULL DEFAULT 'white',
    pinned INTEGER NOT NULL DEFAULT 0,
    has_stages INTEGER NOT NULL DEFAULT 0,
    stage_id INTEGER
)
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute(SCHEMA)
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


COLORS = ["white", "yellow", "green", "blue", "pink", "purple"]


def read_input():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    color = data.get("color", "white")
    if color not in COLORS:
        color = "white"
    pinned = 1 if data.get("pinned") else 0
    return title, description, color, pinned


def find_task(task_id):
    row = get_db().execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()
    return dict(row) if row else None


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/tasks")
def list_tasks():
    rows = get_db().execute("SELECT * FROM task ORDER BY pinned DESC, id DESC").fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/api/tasks")
def create_task():
    title, description, color, pinned = read_input()
    if not title:
        return jsonify(error="Title is required"), 400
    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO task (title, description, color, pinned) VALUES (?, ?, ?, ?)",
            (title, description, color, pinned),
        )
    return jsonify(find_task(cursor.lastrowid)), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    if not find_task(task_id):
        return jsonify(error="Task not found"), 404
    title, description, color, pinned = read_input()
    if not title:
        return jsonify(error="Title is required"), 400
    with get_db() as db:
        db.execute(
            "UPDATE task SET title = ?, description = ?, color = ?, pinned = ? WHERE id = ?",
            (title, description, color, pinned, task_id),
        )
    return jsonify(find_task(task_id))


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    if not find_task(task_id):
        return jsonify(error="Task not found"), 404
    with get_db() as db:
        db.execute("DELETE FROM task WHERE id = ?", (task_id,))
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)