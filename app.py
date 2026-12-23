import json
import os
import time

import psycopg
from flask import Flask, g, jsonify, request
from psycopg.rows import dict_row

DATABASE_URL = os.getenv("DATABASE_URL")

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
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS notes (
                        id SERIAL PRIMARY KEY,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )

            print("Database initialized successfully.")
            return

        except psycopg.OperationalError as error:
            print(
                f"Database connection attempt "
                f"{attempt}/{MAX_RETRIES} failed: {error}"
            )

            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    "Could not connect to PostgreSQL "
                    "after multiple attempts"
                ) from error

            time.sleep(RETRY_DELAY)


def create_app():
    """Create and configure the Flask application."""
    application = Flask(__name__)
    application.logger.setLevel("INFO")

    @application.before_request
    def start_request_timer():
        g.start_time = time.perf_counter()

    @application.after_request
    def log_request(response):
        duration_ms = round(
            (time.perf_counter() - g.start_time) * 1000,
            2,
        )

        log_entry = {
            "method": request.method,
            "path": request.path,
            "status": response.status_code,
            "duration_ms": duration_ms,
        }

        application.logger.info(json.dumps(log_entry))

        return response

    @application.route("/")
    def home():
        return jsonify(
            {
                "message": "Welcome to DevDeploy Notes API!",
                "project": "SkillMe Week 3 DevOps Assignment",
            }
        )

    @application.route("/notes", methods=["GET"])
    def get_notes():
        with get_db_connection() as connection:
            notes = connection.execute(
                """
                SELECT id, content, created_at
                FROM notes
                ORDER BY id
                """
            ).fetchall()

        return jsonify(notes)

    @application.route("/notes", methods=["POST"])
    def create_note():
        data = request.get_json(silent=True)

        if not data or not isinstance(data.get("content"), str):
            return jsonify(
                {"error": "A note content string is required"}
            ), 400

        content = data["content"].strip()

        if not content:
            return jsonify(
                {"error": "Note content cannot be empty"}
            ), 400

        with get_db_connection() as connection:
            note = connection.execute(
                """
                INSERT INTO notes (content)
                VALUES (%s)
                RETURNING id, content, created_at
                """,
                (content,),
            ).fetchone()

        return jsonify(note), 201

    @application.route("/health")
    def health():
        try:
            with get_db_connection() as connection:
                connection.execute("SELECT 1")

            return jsonify(
                {
                    "status": "ok",
                    "database": "connected",
                }
            ), 200

        except (psycopg.Error, RuntimeError):
            return jsonify(
                {
                    "status": "error",
                    "database": "unavailable",
                }
            ), 503

    return application

app = create_app()


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=8000, debug=False)
