import csv

from app.services.audit import write_results
from openpyxl import load_workbook


def test_original_and_normalized_values(tmp_path, clean):
    result = clean(
        "id,name\n001,anna\n001,=1+1",
        rules={"name": ["title"]},
        keys=["id"],
        drop_duplicates=True,
    )
    write_results(result, tmp_path)
    with open(tmp_path / "audit.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert rows[0]["original"] == "anna" and rows[0]["normalized"] == "Anna"
    assert rows[1]["action"] == "removed" and rows[1]["source_row"] == "3"
    assert load_workbook(tmp_path / "cleaned.xlsx").active["A2"].value == "001"


def test_formula_safe(clean, tmp_path):
    write_results(clean("id,value\n1,=1+2"), tmp_path)
    assert load_workbook(tmp_path / "cleaned.xlsx").active["B2"].value == "'=1+2"
