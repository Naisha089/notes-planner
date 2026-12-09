import sqlite3
from pathlib import Path
from urllib.parse import urlparse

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
);

CREATE TABLE IF NOT EXISTS checklist_item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    text TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS link (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL,
    url TEXT NOT NULL
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.executescript(SCHEMA)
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


def is_safe_url(url):
    # Only real web addresses. This blocks things like javascript:
    if len(url) > 2000:
        return False
    parts = urlparse(url)
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def find_task(task_id):
    row = get_db().execute("SELECT * FROM task WHERE id = ?", (task_id,)).fetchone()
    return dict(row) if row else None


def find_item(item_id):
    row = get_db().execute("SELECT * FROM checklist_item WHERE id = ?", (item_id,)).fetchone()
    return dict(row) if row else None


def find_link(link_id):
    row = get_db().execute("SELECT * FROM link WHERE id = ?", (link_id,)).fetchone()
    return dict(row) if row else None


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/tasks")
def list_tasks():
    db = get_db()
    tasks = [dict(row) for row in db.execute("SELECT * FROM task ORDER BY pinned DESC, id DESC")]
    items = [dict(row) for row in db.execute("SELECT * FROM checklist_item ORDER BY id")]
    links = [dict(row) for row in db.execute("SELECT * FROM link ORDER BY id")]
    for task in tasks:
        task["checklist"] = [item for item in items if item["task_id"] == task["id"]]
        task["links"] = [link for link in links if link["task_id"] == task["id"]]
    return jsonify(tasks)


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
        db.execute("DELETE FROM checklist_item WHERE task_id = ?", (task_id,))
        db.execute("DELETE FROM link WHERE task_id = ?", (task_id,))
        db.execute("DELETE FROM task WHERE id = ?", (task_id,))
    return "", 204


@app.post("/api/tasks/<int:task_id>/checklist")
def add_item(task_id):
    if not find_task(task_id):
        return jsonify(error="Task not found"), 404
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify(error="Text is required"), 400
    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO checklist_item (task_id, text) VALUES (?, ?)",
            (task_id, text),
        )
    return jsonify(find_item(cursor.lastrowid)), 201


@app.put("/api/checklist/<int:item_id>")
def update_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify(error="Item not found"), 404
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", item["text"])).strip()
    if not text:
        return jsonify(error="Text is required"), 400
    done = 1 if data.get("done", item["done"]) else 0
    with get_db() as db:
        db.execute(
            "UPDATE checklist_item SET text = ?, done = ? WHERE id = ?",
            (text, done, item_id),
        )
    return jsonify(find_item(item_id))


@app.delete("/api/checklist/<int:item_id>")
def delete_item(item_id):
    if not find_item(item_id):
        return jsonify(error="Item not found"), 404
    with get_db() as db:
        db.execute("DELETE FROM checklist_item WHERE id = ?", (item_id,))
    return "", 204


@app.post("/api/tasks/<int:task_id>/links")
def add_link(task_id):
    if not find_task(task_id):
        return jsonify(error="Task not found"), 404
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", "")).strip()
    if not is_safe_url(url):
        return jsonify(error="Link must start with http:// or https://"), 400
    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO link (task_id, url) VALUES (?, ?)",
            (task_id, url),
        )
    return jsonify(find_link(cursor.lastrowid)), 201


@app.delete("/api/links/<int:link_id>")
def delete_link(link_id):
    if not find_link(link_id):
        return jsonify(error="Link not found"), 404
    with get_db() as db:
        db.execute("DELETE FROM link WHERE id = ?", (link_id,))
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
    