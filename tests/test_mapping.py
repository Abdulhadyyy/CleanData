import pytest
from app.schemas import Plan
from app.services.column_mapper import columns, suggest
from app.services.file_reader import InputError


def test_aliases():
    assert suggest([{"headers": ["customer number", "E-mail", "Town"]}]) == [
        ["Customer ID", "Email", "City"]
    ]


@pytest.mark.parametrize("mapping", [[["x", "x"]], [["x", ""]], [["x"]], []])
def test_mapping_errors(mapping):
    with pytest.raises(InputError):
        columns([{"headers": ["a", "b"]}], Plan(mapping=mapping))
