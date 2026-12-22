import csv
import re
from datetime import datetime
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile

from openpyxl import load_workbook

from app.config import MAX_BYTES, MAX_CELLS, MAX_COLUMNS, MAX_ROWS


class InputError(ValueError):
    pass


def cell(value):
    if value is None:
        return ""
    if isinstance(value, datetime) and not value.time():
        return value.date().isoformat()
    text = str(value)
    if len(text) > 4000 or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", text):
        raise InputError(
            "A cell contains invalid characters or exceeds 4,000 characters."
        )
    return text


def excel_rows(data):
    with ZipFile(BytesIO(data)) as archive:
        if (
            sum(x.file_size for x in archive.infolist()) > 32 * 1024**2
            or len(archive.infolist()) > 500
        ):
            raise InputError("Workbook exceeds the expanded size limit.")
    book = load_workbook(
        BytesIO(data), read_only=True, data_only=False, keep_links=False
    )
    try:
        sheet = book.worksheets[0]
        if (sheet.max_column or 0) > MAX_COLUMNS or (sheet.max_row or 0) > MAX_ROWS + 1:
            raise InputError("Worksheet exceeds 80 columns or 10,000 rows.")
        sheet.reset_dimensions()
        for row in sheet.iter_rows():
            if any(c.data_type == "f" for c in row):
                raise InputError(
                    "Replace formulas with values before uploading this worksheet."
                )
            yield [c.value for c in row]
    finally:
        book.close()


def parse(name, data):
    ext = Path(name).suffix.lower()
    if ext not in (".csv", ".xlsx"):
        raise InputError("Only CSV and XLSX files are supported.")
    if not data or len(data) > MAX_BYTES:
        raise InputError("Use a nonempty file up to 5 MB.")
    try:
        if ext == ".xlsx":
            stream = excel_rows(data)
        else:
            content = data.decode("utf-8-sig")
            try:
                dialect = csv.Sniffer().sniff(content[:4096], delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            stream = csv.reader(StringIO(content, newline=""), dialect, strict=True)
        headers = [cell(c).strip() for c in next(stream)]
        if (
            not headers
            or len(headers) > MAX_COLUMNS
            or not all(headers)
            or any(len(c) > 100 for c in headers)
            or len(set(headers)) != len(headers)
        ):
            raise InputError("Use 1–80 unique, nonempty headers up to 100 characters.")
        rows = []
        for i, row in enumerate(stream, 2):
            if i > MAX_ROWS + 1:
                raise InputError("Limit each worksheet to 10,000 records.")
            if not row or all(v in ("", None) for v in row):
                continue
            if len(row) > len(headers) or (ext == ".csv" and len(row) != len(headers)):
                raise InputError(f"Row {i} has a different width from the header.")
            if (len(rows) + 1) * len(headers) > MAX_CELLS:
                raise InputError("Source exceeds 200,000 cells.")
            rows.append([i, [cell(c) for c in row] + [""] * (len(headers) - len(row))])
        if not rows:
            raise InputError("No records found below the header.")
        return dict(name=name, headers=headers, rows=rows, size=len(data))
    except InputError:
        raise
    except Exception as e:
        raise InputError(
            "Unreadable file. Use a UTF-8 CSV or valid XLSX workbook."
        ) from e
