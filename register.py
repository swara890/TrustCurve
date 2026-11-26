"""
register.py - loads the public incident register (data/incident_register.csv)
and matches scheme names typed by users.
"""
import csv
import difflib
import os
import re

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "incident_register.csv")
_ROWS = None


def normalise(name):
    """Lower-case letters and digits only: 'Apex Biz-Corp LLP' -> 'apexbizcorpllp'."""
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def load():
    global _ROWS
    if _ROWS is None:
        with open(_PATH, encoding="utf-8", newline="") as f:
            _ROWS = list(csv.DictReader(f))
    return _ROWS


def name_matches(a, b):
    """True if two scheme names are probably the same entity."""
    ka, kb = normalise(a), normalise(b)
    if not ka or not kb:
        return False
    if ka == kb:
        return True
    if len(ka) >= 5 and len(kb) >= 5 and (ka in kb or kb in ka):
        return True
    return difflib.SequenceMatcher(None, ka, kb).ratio() >= 0.85


def find(name):
    """Documented incidents matching the name. The illustrative row is never counted as evidence."""
    if not (name or "").strip():
        return []
    hits = []
    for row in load():
        if row["documented"] != "yes":
            continue
        names = [row["scheme"]] + [a for a in row["aliases"].split("|") if a]
        if any(name_matches(name, n) for n in names):
            hits.append(row)
    return hits


def canonical_key(name):
    """Key used to group community reports about the same entity."""
    hits = find(name)
    if hits:
        return normalise(hits[0]["scheme"])
    return normalise(name)


def stats():
    rows = load()
    documented = [r for r in rows if r["documented"] == "yes"]
    return {"total_rows": len(rows), "documented": len(documented),
            "illustrative": len(rows) - len(documented)}
