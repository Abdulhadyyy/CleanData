from app.services.analyzer import analyze
from app.services.file_reader import InputError
from app.services.merger import merge


def preview(files, plan):
    cols, rows = merge(files, plan)
    for rules in plan.rules.values():
        if len(set(rules) - {"trim"}) > 1:
            raise InputError("Choose one conversion per column.")
    analyze(rows, plan, cols)
    keep = set(plan.keep)
    for row in rows:
        reasons = []
        if plan.drop_duplicates and row["duplicate_of"]:
            reasons.append("duplicate")
        if plan.drop_missing and row["required_missing"]:
            reasons.append("missing required field")
        row["reasons"] = reasons
        row["override"] = row["id"] in keep
        row["remove"] = bool(reasons and not row["override"])
    stats = dict(
        total=len(rows),
        duplicates=sum(bool(r["duplicate_of"]) for r in rows),
        missing=sum(len(r["missing"]) for r in rows),
        changed=sum(bool(r["changed"]) for r in rows),
        issues=sum(len(r["issues"]) for r in rows),
        remove=sum(r["remove"] for r in rows),
    )
    return dict(columns=cols, rows=rows, stats=stats, plan=plan.model_dump())
