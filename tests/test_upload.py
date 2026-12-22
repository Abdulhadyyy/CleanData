from io import BytesIO

import pytest
from app.services.file_reader import InputError, parse
from openpyxl import Workbook


@pytest.mark.parametrize(
    "filename,data",
    [
        ("file.csv", b""),
        ("test.txt", b"a\n1"),
        ("file.xlsx", b"broken"),
        ("f.csv", b"a,a\n1,2"),
        ("f.csv", b"a,b\nx,y,z"),
        ("f.csv", b"name\n\x00"),
        ("f.csv", b"a,b\n"),
    ],
)
def test_invalid(filename, data):
    with pytest.raises(InputError):
        parse(filename, data)


def test_xlsx_formula():
    file = BytesIO()
    book = Workbook()
    book.active.append(["number"])
    book.active.append(["=1+1"])
    book.save(file)
    with pytest.raises(InputError, match="formulas"):
        parse("f.xlsx", file.getvalue())


def test_bom_semicolon():
    result = parse("f.csv", b"\xef\xbb\xbfID;name\n001;Sara")
    assert result["rows"] == [[2, ["001", "Sara"]]]
