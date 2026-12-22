import re

from app.services.file_reader import InputError


def token(name):
    return re.sub(r"[\W_]+", "", name.casefold())


ALIASES = {
    "Customer ID": ["customerid", "custid", "customernumber"],
    "Name": ["name", "customername", "fullname"],
    "Email": ["email", "emailaddress"],
    "City": ["city", "town"],
    "Amount": ["amount", "orderamount", "total"],
    "Order date": ["orderdate", "date"],
}


def suggest(files):
    names = {alias: key for key, aliases in ALIASES.items() for alias in aliases}
    mapping = []
    for file in files:
        targets = []
        for heading in file["headers"]:
            key = token(heading) or heading
            target = names.setdefault(key, heading)
            if target in targets:
                target = heading
            base = target
            count = 2
            while target in targets:
                target = f"{base[:95]} {count}"
                count += 1
            targets.append(target)
        mapping.append(targets)
    return mapping


def columns(files, plan):
    from app.services.file_reader import cell

    if len(files) != len(plan.mapping):
        raise InputError("Map every file.")
    for file, names in zip(files, plan.mapping):
        if len(names) != len(file["headers"]) or len(names) != len(set(names)):
            raise InputError(
                "Each source column needs a unique destination within its file."
            )
        if any(not n.strip() or cell(n) != n.strip() or len(n) > 100 for n in names):
            raise InputError(
                "Use destination names of 1–100 characters without surrounding spaces."
            )
    cols = list(dict.fromkeys(n for names in plan.mapping for n in names))
    if (set(plan.keys) | set(plan.required) | set(plan.rules)) - set(cols):
        raise InputError("Check the column rules after editing your mapping.")
    if plan.drop_missing and not plan.required:
        raise InputError("Select at least one required column.")
    return cols
