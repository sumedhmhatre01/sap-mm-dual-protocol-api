import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.exception_handler import general_exception_handler


@pytest.fixture
def test_app():
    app = FastAPI()

    app.add_exception_handler(
        Exception,
        general_exception_handler,
    )

    @app.get("/test-error")
    def trigger_error():
        raise RuntimeError("Simulated internal application error")

    return app


def test_general_exception_handler_returns_500(test_app):
    client = TestClient(
        test_app,
        raise_server_exceptions=False,
    )

    response = client.get("/test-error")

    assert response.status_code == 500

    assert response.json() == {"detail": "Internal server error."}
