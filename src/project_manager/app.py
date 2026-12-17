"""
Лабораторна робота № 9. Веб-додаток «Система управління проектами» на Flask.
Дані зберігаються в базі SQLite (projects.db).
"""
import os
import sqlite3

from flask import Flask, g, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL
);
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    content VARCHAR(255) NOT NULL,
    deadline DATE,
    done BOOLEAN NOT NULL DEFAULT 0
);
"""


def create_app(db_path=None):
    """
    Створює і налаштовує Flask-додаток.

    Args:
        db_path: Шлях до файлу SQLite (для тестів можна передати тимчасовий).
    """
    app = Flask(__name__)
    app.config["DATABASE"] = db_path or os.path.join(BASE_DIR, "projects.db")

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db

    @app.teardown_appcontext
    def close_db(error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    with app.app_context():
        get_db().executescript(SCHEMA)

    @app.route("/")
    def index():
        db = get_db()
        projects = db.execute("SELECT * FROM projects ORDER BY id").fetchall()
        tasks = db.execute(
            "SELECT * FROM tasks ORDER BY done, deadline IS NULL, deadline, id"
        ).fetchall()
        by_project = {p["id"]: [t for t in tasks if t["project_id"] == p["id"]]
                      for p in projects}
        total = len(tasks)
        finished = sum(1 for t in tasks if t["done"])
        return render_template("index.html", projects=projects, by_project=by_project,
                               total=total, finished=finished)

    @app.route("/add_project", methods=["POST"])
    def add_project():
        name = request.form.get("name", "").strip()
        if name:
            db = get_db()
            db.execute("INSERT INTO projects (name) VALUES (?)", (name,))
            db.commit()
        return redirect(url_for("index"))

    @app.route("/delete_project/<int:project_id>", methods=["POST"])
    def delete_project(project_id):
        db = get_db()
        db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        db.commit()
        return redirect(url_for("index"))

    @app.route("/add", methods=["POST"])
    def add_task():
        content = request.form.get("content", "").strip()
        deadline = request.form.get("deadline", "").strip() or None
        try:
            project_id = int(request.form.get("project_id", ""))
        except ValueError:
            return redirect(url_for("index"))
        db = get_db()
        exists = db.execute("SELECT 1 FROM projects WHERE id = ?", (project_id,)).fetchone()
        if content and exists:
            db.execute(
                "INSERT INTO tasks (project_id, content, deadline) VALUES (?, ?, ?)",
                (project_id, content, deadline),
            )
            db.commit()
        return redirect(url_for("index"))

    @app.route("/done/<int:task_id>", methods=["POST"])
    def done(task_id):
        db = get_db()
        db.execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
        db.commit()
        return redirect(url_for("index"))

    @app.route("/delete/<int:task_id>", methods=["POST"])
    def delete_task(task_id):
        db = get_db()
        db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db.commit()
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
