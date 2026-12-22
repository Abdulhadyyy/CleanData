from app.services.exporter import export


def write_results(result, folder):
    audit = []
    cleaned = []
    for row in result["rows"]:
        if not row["remove"]:
            cleaned.append(row["after"])
        action = (
            "removed"
            if row["remove"]
            else "kept by user"
            if row["override"]
            else "updated"
            if row["changed"]
            else "unchanged"
        )
        base = dict(
            record=row["id"],
            file_index=row["source"],
            source_file=row["file"],
            source_row=row["line"],
            action=action,
            reason=" | ".join(row["reasons"]),
            duplicate_of=str(row["duplicate_of"] or ""),
            missing=" | ".join(row["missing"]),
            issues=" | ".join(row["issues"]),
        )
        for column in row["changed"] or [None]:
            audit.append(
                dict(
                    **base,
                    column=column or "",
                    original=row["before"].get(column, ""),
                    normalized=row["after"].get(column, ""),
                )
            )
    export(cleaned, result["columns"], folder, "cleaned")
    export(audit, list(audit[0]), folder, "audit", excel=False)
