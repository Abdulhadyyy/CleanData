import re
from datetime import datetime
from decimal import Decimal


def missing(value):
    return value.strip().casefold() in ("", "null", "none", "na", "n/a", "-")


def normalize(value, rules):
    if not rules:
        return value
    if missing(value):
        return "" if "trim" in rules else value
    if "trim" in rules:
        value = " ".join(value.split())
    if "title" in rules:
        value = value.title()
    elif "lower" in rules:
        value = value.lower()
    elif "upper" in rules:
        value = value.upper()
    if "date" in rules:
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%d %b %Y"):
            try:
                return datetime.strptime(value, fmt).date().isoformat()
            except ValueError:
                continue
        raise ValueError("Unrecognized date")
    if "number" in rules:
        if not re.fullmatch(r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?", value):
            raise ValueError("Unrecognized amount")
        return format(Decimal(value.replace(",", "")), "f")
    return value
