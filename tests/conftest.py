import pytest
from app.api import routes
from app.main import app
from app.schemas import Plan
from app.services.cleaner import preview
from app.services.file_reader import parse
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(routes, "UPLOAD", tmp_path / "uploads")
    monkeypatch.setattr(routes, "OUTPUT", tmp_path / "outputs")
    with TestClient(app, headers={"X-Workspace": "local"}) as c:
        yield c


@pytest.fixture
def clean():
    def run(csv, **options):
        file = parse("input.csv", csv.encode())
        return preview([file], Plan(mapping=[file["headers"]], **options))

    return run
