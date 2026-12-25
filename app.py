
from flask import Flask, render_template
import sqlite3
import requests

app = Flask(__name__)

DATABASE = "quotes.db"
API_URL = "https://dummyjson.com/quotes/random"
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL UNIQUE,
            author TEXT NOT NULL,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = get_db()
    history = conn.execute("""
        SELECT * FROM history
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()
    conn.close()

    quote = None
    message = None

    try:
        response = requests.get(API_URL, timeout=5)
        response.raise_for_status()
        data = response.json()

        quote_text = data["quote"]
        author = data["author"]

        conn = get_db()
        cursor = conn.execute("""
            INSERT OR IGNORE INTO history (text, author)
            VALUES (?, ?)
        """, (quote_text, author))

        conn.commit()
        conn.close()

        quote = {
            "text": quote_text,
            "author": author
        }

        # Refresh history after saving
        conn = get_db()
        history = conn.execute("""
            SELECT * FROM history
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()
        conn.close()

    except (requests.RequestException, ValueError, KeyError):
        message = "Sorry, quotes are temporarily unavailable. Please try again."

    return render_template(
        "index.html",
        quote=quote,
        history=history,
        message=message
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
