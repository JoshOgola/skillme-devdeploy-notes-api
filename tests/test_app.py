import pytest

from app import create_app


@pytest.fixture
def client():
    application = create_app()
    application.config["TESTING"] = True

    return application.test_client()


def test_health_endpoint(client, monkeypatch):
    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, query):
            assert query == "SELECT 1"

    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: FakeConnection(),
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "database": "connected",
    }


def test_health_endpoint_database_failure(client, monkeypatch):
    def failed_connection():
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        "app.get_db_connection",
        failed_connection,
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.get_json() == {
        "status": "error",
        "database": "unavailable",
    }


def test_home_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Welcome to DevDeploy Notes API!" in response.get_json()["message"]


def test_create_note_with_missing_content(client):
    response = client.post("/notes", json={})

    assert response.status_code == 400


def test_create_note_with_empty_content(client):
    response = client.post("/notes", json={"content": ""})

    assert response.status_code == 400


def test_create_note_with_whitespace_content(client):
    response = client.post("/notes", json={"content": "   "})

    assert response.status_code == 400


def test_create_note_with_valid_content(client, monkeypatch):
    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, query, parameters):
            self.parameters = parameters
            return self

        def fetchone(self):
            return {
                "id": 1,
                "content": "My first automated test",
                "created_at": "2026-12-22",
            }

    monkeypatch.setattr(
        "app.get_db_connection",
        lambda: FakeConnection(),
    )

    response = client.post(
        "/notes",
        json={"content": "My first automated test"},
    )

    assert response.status_code == 201
    assert response.get_json()["content"] == "My first automated test"
