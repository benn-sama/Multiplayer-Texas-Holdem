from fastapi import FastAPI
from fastapi.testclient import TestClient
from pytest import fixture
from routes.login import router


@fixture
def app():
    _app = FastAPI()
    _app.include_router(router)
    return _app


@fixture
def client(app):
    return TestClient(app)


@fixture
def mock_user():
    class FakeUser:
        id = 1
        username = "mark"
        password = "hashed_pass"

    return FakeUser()


@fixture
def mock_db_session(monkeypatch, mock_user):
    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return mock_user

    class FakeSession:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def query(self, *args, **kwargs):
            return FakeQuery()

    monkeypatch.setattr("routes.login.Session", lambda *a, **kw: FakeSession())


@fixture
def mock_db_session_no_user(monkeypatch):
    class FakeQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return None

    class FakeSession:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def query(self, *args, **kwargs):
            return FakeQuery()

    monkeypatch.setattr("routes.login.Session", lambda *a, **kw: FakeSession())


def test_login_username_too_long(client):
    long_username = "a" * 33
    response = client.post("/auth/login", data={"username": long_username, "password": "pass"})
    assert response.status_code == 422


def test_login_password_too_long(client):
    long_password = "p" * 129
    response = client.post("/auth/login", data={"username": "mark", "password": long_password})
    assert response.status_code == 422


def test_login_empty_username(client):
    response = client.post("/auth/login", data={"username": "", "password": "pass"})
    assert response.status_code == 422


def test_login_token(client, monkeypatch, mock_db_session):
    captured = {}

    monkeypatch.setattr("routes.login.verify_password", lambda plain, hashed: True)
    monkeypatch.setattr(
        "routes.login.create_access_token",
        lambda user_id: captured.update({"user_id": user_id}) or "tok",
    )

    client.post("/auth/login", data={"username": "mark", "password": "hashed_pass"})

    assert captured["user_id"] == 1
