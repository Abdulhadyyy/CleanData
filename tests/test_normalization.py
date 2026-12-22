import pytest
from app.services.normalizer import normalize


@pytest.mark.parametrize(
    "value,conversion,expected",
    [
        ("  mary    Li ", "title", "Mary Li"),
        ("  NAME@HOST.COM ", "lower", "name@host.com"),
        ("ab", "upper", "AB"),
        ("31/01/2026", "date", "2026-01-31"),
        ("1,013.00", "number", "1013.00"),
    ],
)
def test_normalize(value, conversion, expected):
    assert normalize(value, ["trim", conversion]) == expected


def test_selective(clean):
    result = clean("name,date\n alice ,not-a-date", rules={"date": ["date"]})
    row = result["rows"][0]
    assert row["before"] == row["after"] and row["issues"]


def test_conflicting_rules(clean):
    with pytest.raises(ValueError):
        clean("x\na", rules={"x": ["lower", "upper"]})


def test_negative_amount_is_preserved():
    from app.services.exporter import safe

    assert safe("-123.45") == "-123.45"
    assert safe("-1+2") == "'-1+2"
