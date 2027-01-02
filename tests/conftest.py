import os
import subprocess
from contextlib import contextmanager
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from app.main import app


@contextmanager
def serve(app, port):
    """Run an app as a real server and give its process, whose output is the log."""
    server = subprocess.Popen(
        ["uvicorn", app, "--port", str(port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        for line in server.stdout:
            if "Uvicorn running on" in line:
                break
        yield server
    finally:
        server.terminate()


@pytest.fixture(scope="session")
def own_database():
    """Keep the tests away from the data of a running stack, which is on the same server."""
    server = os.environ["DATABASE_URL"]
    name = f"test_{uuid4().hex}"
    with (
        psycopg.connect(server, autocommit=True) as db,
        pytest.MonkeyPatch.context() as patch,
    ):
        db.execute(f"CREATE DATABASE {name}")
        patch.setenv("DATABASE_URL", make_conninfo(server, dbname=name))
        yield
        db.execute(f"DROP DATABASE {name}")


@pytest.fixture(scope="session")
def fake_llm():
    with (
        serve("tests.fake_llm:app", 8002),
        pytest.MonkeyPatch.context() as patch,
    ):
        patch.setenv("GEMINI_URL", "http://localhost:8002")
        patch.setenv("GEMINI_TIMEOUT", "2")
        yield


@pytest.fixture(scope="session")
def client(own_database, fake_llm):
    # Starting the app loads the law into the database
    with TestClient(app) as client:
        yield client
