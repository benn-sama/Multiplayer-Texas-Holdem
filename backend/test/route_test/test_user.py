from fastapi import FastAPI
from routes.user import router
from fastapi.testclient import TestClient
from pytest import fixture
from security.auth import require_valid_token


@fixture
def app():
    _app = FastAPI()
    _app.include_router(router)
    return _app


@fixture
def client(app):
    app = FastAPI()
    app.include_router(router)

    app.dependency_overrides[require_valid_token] = lambda: True

    return TestClient(app)


@fixture
def mock_user():
    class FakeUser:
        id = 1
        username = "mark"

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

    monkeypatch.setattr("routes.user.Session", lambda *a, **kw: FakeSession())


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

    monkeypatch.setattr("routes.user.Session", lambda *a, **kw: FakeSession())


def test_get_user(client, mock_db_session):
    response = client.get("/users/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["username"] == "mark"
