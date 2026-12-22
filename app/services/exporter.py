import pandas as pd


def safe(value):
    """Keep spreadsheet apps from interpreting untrusted cells as formulas."""
    if isinstance(value, str) and (
        value.lstrip().startswith(("=", "+", "-", "@"))
        and not (value.startswith("-") and value[1:].replace(".", "", 1).isdigit())
        or value.startswith(("\t", "\n", "\r"))
    ):
        return "'" + value
    return value


def export(rows, columns, folder, stem, excel=True):
    frame = pd.DataFrame(rows, columns=columns).map(safe)
    frame.columns = [safe(key) for key in frame.columns]
    frame.to_csv(folder / f"{stem}.csv", encoding="utf-8-sig", index=False, lineterminator="\n")
    if excel:
        with pd.ExcelWriter(folder / f"{stem}.xlsx", engine="openpyxl") as writer:
            frame.to_excel(writer, sheet_name="Records", index=False)
            sheet = writer.sheets["Records"]
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for cells in sheet.columns:
                sheet.column_dimensions[cells[0].column_letter].width = min(
                    52, max(13, 3 + max(len(str(c.value)) for c in cells))
                )
