from app.config import MAX_CELLS, MAX_COLUMNS, MAX_ROWS
from app.services.column_mapper import columns
from app.services.file_reader import InputError


def merge(files, plan):
    cols = columns(files, plan)
    count = sum(len(f["rows"]) for f in files)
    if count > MAX_ROWS or len(cols) > MAX_COLUMNS or len(cols) * count > MAX_CELLS:
        raise InputError("Combined limit is 10,000 rows, 80 columns and 200,000 cells.")
    records = []
    for index, (file, names) in enumerate(zip(files, plan.mapping), 1):
        for line, values in file["rows"]:
            source = dict(zip(names, values))
            records.append(
                dict(
                    id=len(records) + 1,
                    file=file["name"],
                    source=index,
                    line=line,
                    before={key: source.get(key, "") for key in cols},
                )
            )
    return cols, records
