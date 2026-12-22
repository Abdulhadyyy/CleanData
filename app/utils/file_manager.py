import json
import re
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from fastapi.responses import FileResponse


def atomic_json(path: Path, data):
    tmp = path.with_suffix("." + uuid4().hex + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def directory(root, uid):
    if not re.fullmatch(r"[a-f0-9]{32}", uid) or not (root / uid).is_dir():
        raise HTTPException(404, "Workspace not found. Please start again.")
    return root / uid


def read(path):
    if not path.is_file():
        raise HTTPException(404, "This result is unavailable.")
    return json.loads(path.read_text(encoding="utf-8"))


def download(folder, name, allowed):
    if name not in allowed or not (folder / name).is_file():
        raise HTTPException(404, "Export is unavailable.")
    return FileResponse(folder / name, filename=name)
