from datetime import datetime, timezone
import sqlite3

import requests
from flask import Flask, jsonify, render_template


app = Flask(__name__)
DATABASE = "quotes.db"
QUOTES_API = "https://dummyjson.com/quotes/random"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS quote_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                author TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
            """
        )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/quote")
def new_quote():
    try:
        response = requests.get(QUOTES_API, timeout=5)
        response.raise_for_status()
        data = response.json()
        text = data.get("quote", "").strip()
        author = data.get("author", "Unknown").strip() or "Unknown"

        if not text:
            raise ValueError("The quotes API returned an empty quote")

        with get_db() as connection:
            existing = connection.execute(
                "SELECT 1 FROM quote_history WHERE text = ? LIMIT 1", (text,)
            ).fetchone()

            if existing is None:
                connection.execute(
                    "INSERT INTO quote_history (text, author, fetched_at) VALUES (?, ?, ?)",
                    (text, author, datetime.now(timezone.utc).isoformat()),
                )
    except (requests.RequestException, ValueError, KeyError):
        with get_db() as connection:
            rows = connection.execute(
                """
                SELECT text, author, fetched_at
                FROM quote_history
                ORDER BY id DESC
                LIMIT 10
                """
            ).fetchall()
        history = [dict(row) for row in rows]
        return (
            jsonify(
                {
                    "error": "We couldn't reach the quote service. Please try again.",
                    "quote": history[0] if history else None,
                    "history": history,
                }
            ),
            200,
        )

    with get_db() as connection:
        rows = connection.execute(
            """
            SELECT text, author, fetched_at
            FROM quote_history
            ORDER BY id DESC
            LIMIT 10
            """
        ).fetchall()

    return jsonify(
        {
            "quote": {"text": text, "author": author},
            "history": [dict(row) for row in rows],
        }
    )


init_db()


if __name__ == "__main__":
    app.run(debug=True)
