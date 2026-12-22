import csv
import io
from io import BytesIO

from app.config import SAMPLES
from openpyxl import load_workbook


def test_full_sample(client, tmp_path):
    assert "Cleaning workspace" in client.get("/").text
    data = client.post("/api/sample").json()
    uid = data["id"]
    config = dict(
        mapping=data["mapping"],
        rules={
            "Name": ["trim", "title"],
            "Email": ["trim", "lower"],
            "City": ["trim", "title"],
            "Amount": ["trim", "number"],
            "Order date": ["trim", "date"],
            "Customer ID": ["trim"],
        },
        keys=["Customer ID"],
        required=["Email"],
        drop_duplicates=True,
    )
    preview = client.post("/api/preview/" + uid, json=config).json()
    assert preview["stats"] == dict(
        total=36, duplicates=4, missing=5, changed=19, issues=0, remove=4
    )
    assert not (tmp_path / "outputs").exists()
    path = f"/api/apply/{uid}/{preview['id']}"
    assert client.post(path, json={}).status_code == 422
    assert not (tmp_path / "outputs").exists()
    client.post("/api/preview/" + uid, json=dict(config, drop_duplicates=False))
    job = client.post(path, json={"confirm": "apply"}).json()
    assert job["count"] == 32
    base = "/api/exports/" + job["id"] + "/"
    assert (
        client.get(base + "cleaned.csv").content
        == (SAMPLES / "expected_cleaned.csv").read_bytes()
    )
    assert (
        load_workbook(BytesIO(client.get(base + "cleaned.xlsx").content)).active.max_row
        == 33
    )
    report = client.get(base + "report.json").json()
    assert report["stats"] == preview["stats"]
    audit = list(
        csv.DictReader(
            io.StringIO(client.get(base + "audit.csv").content.decode("utf-8-sig"))
        )
    )
    assert len(set(row["record"] for row in audit)) == 36
    assert client.get(base + "input.json").status_code == 404
    for i, f in enumerate(data["files"], 1):
        file = SAMPLES / f["name"]
        assert (
            tmp_path / "uploads" / uid / f"{i}{file.suffix}"
        ).read_bytes() == file.read_bytes()


def test_multi_file_upload(client):
    data = client.post(
        "/api/upload",
        files=[
            ("files", ("a.csv", b"name\nALICE")),
            ("files", ("b.xlsx", (SAMPLES / "customers_february.xlsx").read_bytes())),
        ],
    ).json()
    assert len(data["files"]) == 2
    assert (
        client.post("/api/preview/" + data["id"], json={"mapping": []}).status_code
        == 400
    )
    assert (
        client.post(
            "/api/preview/" + data["id"], json={"mapping": data["mapping"]}
        ).json()["stats"]["total"]
        == 13
    )


def test_unsupported(client):
    assert (
        client.post("/api/upload", files={"files": ("a.txt", b"bad")}).status_code
        == 400
    )
    assert client.get("/api/exports/invalid/report.json").status_code == 404
