
import os
import time

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

# Create the Flask application
app = Flask(__name__)

# Read database connection settings
DATABASE_URL = os.getenv("DATABASE_URL")

# Database startup settings
MAX_RETRIES = 10
RETRY_DELAY = 2


def get_db_connection():
    """Create a connection to PostgreSQL."""
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is not set")

    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def initialize_database():
    """Connect to PostgreSQL and create the notes table."""
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is not set")

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with get_db_connection() as connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS notes (
                        id SERIAL PRIMARY KEY,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

            print("Database initialized successfully.")
            return

        except psycopg.OperationalError as error:
            print(
                f"Database connection attempt {attempt}/{MAX_RETRIES} failed: {error}"
            )

            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    "Could not connect to PostgreSQL after multiple attempts"
                ) from error

            time.sleep(RETRY_DELAY)


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to DevDeploy Notes API!",
        "project": "SkillMe Week 2 DevOps Assignment"
    })


# Retrieve all notes
@app.route("/notes", methods=["GET"])
def get_notes():
    with get_db_connection() as connection:
        notes = connection.execute(
            "SELECT id, content, created_at FROM notes ORDER BY id"
        ).fetchall()

    return jsonify(notes)


# Create a new note
@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("content"), str):
        return jsonify({"error": "A note content string is required"}), 400

    content = data["content"].strip()

    if not content:
        return jsonify({"error": "Note content cannot be empty"}), 400

    with get_db_connection() as connection:
        note = connection.execute(
            """
            INSERT INTO notes (content)
            VALUES (%s)
            RETURNING id, content, created_at
            """,
            (content,)
        ).fetchone()

    return jsonify(note), 201


# Health check route
@app.route("/health")
def health():
    return jsonify({"status": "ok"})


# Initialize the database when the application starts
initialize_database()


# Start the application when running directly
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
