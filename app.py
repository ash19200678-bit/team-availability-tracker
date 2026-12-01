from flask import Flask, render_template, jsonify
import sqlite3
import os

app = Flask(__name__)

DATABASE = "team.db"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            available INTEGER NOT NULL DEFAULT 1
        )
    """)

    count = connection.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    if count == 0:
        members = [
            ("Arun", "Python Developer", 1),
            ("Priya", "UI Designer", 1),
            ("Kavin", "Backend Developer", 0),
            ("Divya", "Tester", 1),
            ("Rahul", "Frontend Developer", 0)
        ]

        connection.executemany(
            "INSERT INTO users (name, role, available) VALUES (?, ?, ?)",
            members
        )

    connection.commit()
    connection.close()


@app.route("/")
def home():
    connection = get_db()
    users = connection.execute(
        "SELECT * FROM users ORDER BY id"
    ).fetchall()
    connection.close()

    available_count = sum(user["available"] for user in users)

    return render_template(
        "index.html",
        users=users,
        available_count=available_count,
        unavailable_count=len(users) - available_count
    )


@app.route("/toggle/<int:user_id>", methods=["POST"])
def toggle(user_id):
    connection = get_db()

    user = connection.execute(
        "SELECT available FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if user is None:
        connection.close()
        return jsonify({"success": False}), 404

    new_status = 0 if user["available"] else 1

    connection.execute(
        "UPDATE users SET available = ? WHERE id = ?",
        (new_status, user_id)
    )

    connection.commit()

    counts = connection.execute("""
        SELECT
            SUM(CASE WHEN available = 1 THEN 1 ELSE 0 END),
            SUM(CASE WHEN available = 0 THEN 1 ELSE 0 END)
        FROM users
    """).fetchone()

    connection.close()

    return jsonify({
        "success": True,
        "available": bool(new_status),
        "available_count": counts[0] or 0,
        "unavailable_count": counts[1] or 0
    })


initialize_database()

if __name__ == "__main__":
    app.run(debug=True)
