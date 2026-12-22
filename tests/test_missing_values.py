import pytest


def test_only_required(clean):
    result = clean("id,value\n1,NA\n2,   \n-,OK", required=["id"], drop_missing=True)
    assert result["stats"]["missing"] == 3 and result["stats"]["remove"] == 1


def test_missing_must_be_selected(clean):
    with pytest.raises(ValueError):
        clean("id,name\n,Noor", drop_missing=True)


def test_keeps_complete_copy(clean):
    result = clean(
        "id,name\n1,\n1,Ann",
        keys=["id"],
        required=["name"],
        drop_missing=True,
        drop_duplicates=True,
    )
    assert [row["remove"] for row in result["rows"]] == [True, False]
