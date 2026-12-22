from app.schemas import Plan
from app.services.file_reader import parse
from app.services.merger import merge


def test_union_and_line_numbers():
    a = parse("a.csv", b"id,name\n001,Ann\n\n002,Avi")
    b = parse("b.csv", b"id,city\n004,London")
    cols, rows = merge([a, b], Plan(mapping=[a["headers"], b["headers"]]))
    assert cols == ["id", "name", "city"]
    assert rows[1]["line"] == 4 and rows[2]["before"] == {
        "id": "004",
        "name": "",
        "city": "London",
    }
