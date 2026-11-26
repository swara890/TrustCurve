"""
regulator.py - deposit-scheme legality check (objective O5).

Uses a small curated local JSON list with a visible 'last updated' date.
If the name is not in the list, the answer is 'unknown' - never 'safe'.
"""
import json
import os

from register import normalise, name_matches

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "regulator_list.json")

# Points added to the risk index for each status. Nothing here ever subtracts points.
POINTS = {"flagged_unregistered": 20, "under_investigation": 15, "unknown": 8, "not_checked": 5}


def _load():
    with open(_PATH, encoding="utf-8") as f:
        return json.load(f)


def lookup(name):
    data = _load()
    base = {"checked_on_list_dated": data["last_updated"], "known": False}
    name = (name or "").strip()
    if not name:
        return dict(base, status="not_checked", label="no name entered", points=POINTS["not_checked"],
                    detail="You did not enter a scheme name, so authorisation was not checked. "
                           "Ask for the entity's RBI / SEBI registration before paying.")
    for entry in data["entries"]:
        names = [entry["name"]] + entry.get("aliases", [])
        if any(name_matches(name, n) for n in names):
            return dict(base, status=entry["status"], label=entry["label"], known=True,
                        points=POINTS[entry["status"]], detail=entry["detail"],
                        source=entry["source"], updated=entry["updated"])
    return dict(base, status="unknown", label="not confirmed", points=POINTS["unknown"],
                detail="This name is not in our small curated list (last updated %s). That does NOT mean it is "
                       "authorised. Check rbi.org.in and sebi.gov.in yourself, and ask for written proof of registration."
                       % data["last_updated"])


def laws():
    return _load()["laws"]
