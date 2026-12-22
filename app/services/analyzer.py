from app.services.normalizer import missing, normalize


def analyze(rows, plan, cols):
    seen = {}
    overrides = set(plan.keep)
    for row in rows:
        after = {}
        issues = []
        for key, value in row["before"].items():
            try:
                after[key] = normalize(value, plan.rules.get(key, []))
            except ValueError as exc:
                issues.append(f"{key} — {exc}")
                after[key] = value
        row["after"] = after
        row["issues"] = issues
        row["changed"] = [k for k in cols if row["before"][k] != after[k]]
        row["missing"] = [k for k in cols if missing(after[k])]
        row["required_missing"] = [k for k in plan.required if k in row["missing"]]
        key = tuple(after[c] for c in (plan.keys or cols))
        # Never group records with an incomplete user-selected key.
        matchable = not any(k in row["missing"] for k in plan.keys)
        row["duplicate_of"] = seen.get(key) if matchable else None
        if matchable and not (
            plan.drop_missing and row["required_missing"] and row["id"] not in overrides
        ):
            seen.setdefault(key, row["id"])
