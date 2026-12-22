import re
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException, UploadFile

from app.config import MAX_BYTES, OUTPUT, SAMPLES, UPLOAD
from app.schemas import Approval, Plan
from app.services.audit import write_results
from app.services.cleaner import preview
from app.services.column_mapper import suggest
from app.services.file_reader import InputError, parse
from app.utils.file_manager import atomic_json, directory, download, read
from app.utils.logger import record

router = APIRouter()


def ingest(pairs, sample=False):
    if any(len(name) > 255 or any(ord(c) < 32 for c in name) for name, _ in pairs):
        raise HTTPException(400, "Unsupported filename.")
    if not 1 <= len(pairs) <= 8:
        raise HTTPException(400, "Choose between one and eight files.")
    try:
        files = [parse(name, data) for name, data in pairs]
        mapping = suggest(files)
        preview(files, Plan(mapping=mapping))
    except InputError as exc:
        raise HTTPException(400, str(exc)) from exc
    uid = uuid4().hex
    folder = UPLOAD / uid
    folder.mkdir(parents=True)
    for i, (name, data) in enumerate(pairs, 1):
        (folder / f"{i}{Path(name).suffix.lower()}").write_bytes(data)
    atomic_json(folder / "input.json", files)
    record("upload", uid, files=len(files))
    return dict(
        id=uid,
        sample=sample,
        mapping=mapping,
        files=[
            dict(
                name=f["name"],
                headers=f["headers"],
                size=f["size"],
                count=len(f["rows"]),
            )
            for f in files
        ],
    )


@router.post("/upload")
def upload(files: list[UploadFile]):
    if len(files) > 8:
        raise HTTPException(400, "Select up to eight files.")
    return ingest(
        [
            (
                Path((f.filename or "").replace(chr(92), "/")).name,
                f.file.read(MAX_BYTES + 1),
            )
            for f in files
        ]
    )


@router.post("/sample")
def sample():
    paths = [
        SAMPLES / f"customers_{m}"
        for m in ("january.csv", "february.xlsx", "march.csv")
    ]
    return ingest([(p.name, p.read_bytes()) for p in paths], True)


@router.post("/preview/{uid}")
def inspect(uid: str, plan: Plan):
    folder = directory(UPLOAD, uid)
    try:
        result = preview(read(folder / "input.json"), plan)
    except InputError as e:
        raise HTTPException(400, str(e)) from e
    result["id"] = uuid4().hex
    result["input"] = uid
    # Applying a preview uses its immutable plan, never the next form submission.
    atomic_json(folder / (result["id"] + ".json"), plan.model_dump())
    return result


@router.post("/apply/{uid}/{pid}")
def apply(uid: str, pid: str, approval: Approval):
    folder = directory(UPLOAD, uid)
    if not re.fullmatch("[a-f0-9]{32}", pid):
        raise HTTPException(404, "Invalid preview.")
    plan = Plan.model_validate(read(folder / (pid + ".json")))
    result = preview(read(folder / "input.json"), plan)
    export_id = uuid4().hex
    dest = OUTPUT / export_id
    dest.mkdir(parents=True)
    write_results(result, dest)
    atomic_json(
        dest / "report.json",
        dict(input=uid, preview=pid, plan=result["plan"], stats=result["stats"]),
    )
    record("apply", export_id, **result["stats"])
    return dict(
        id=export_id, count=result["stats"]["total"] - result["stats"]["remove"]
    )


@router.get("/exports/{uid}/{name}")
def file(uid: str, name: str):
    return download(
        directory(OUTPUT, uid),
        name,
        ["cleaned.csv", "cleaned.xlsx", "audit.csv", "report.json"],
    )
