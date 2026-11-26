"""
engine.py - TrustCurve's explainable stage model and Escalation-Risk Index (ERI).

Stages (from PROBLEM_STATEMENT.md section 10):
    S0 Promise -> S1 Bait payout -> S2 Escalation -> S3 Withdrawal friction -> S4 Exit

Design rules (so the tool never gives false reassurance):
  * A successful payout NEVER lowers the risk index. It can only raise it.
  * The tool never says "safe". The lowest level is "No strong escalation signal",
    always followed by a reminder that this is not an endorsement.
  * Every point added to the index comes with a plain-language reason.

Only the Python standard library is used.
"""
import math
import re
from datetime import date, datetime

# ---------------------------------------------------------------- constants

STAGES = [
    {"id": 0, "code": "S0", "name": "Promise"},
    {"id": 1, "code": "S1", "name": "Bait payout"},
    {"id": 2, "code": "S2", "name": "Escalation"},
    {"id": 3, "code": "S3", "name": "Withdrawal friction"},
    {"id": 4, "code": "S4", "name": "Exit"},
]

# Headline shown to the user, in three languages.
# NOTE: Kannada and Marathi lines are machine-drafted and need native-speaker review.
HEADLINES = {
    0: {
        "en": "Stage 0 - Promise only. No payout yet. Verify before you deposit anything.",
        "kn": "ಹಂತ 0 — ಕೇವಲ ಭರವಸೆ. ಇನ್ನೂ ಹಣ ಪಾವತಿಯಾಗಿಲ್ಲ. ಹೂಡಿಕೆ ಮಾಡುವ ಮೊದಲು ಪರಿಶೀಲಿಸಿ.",
        "mr": "टप्पा 0 — फक्त आश्वासन. अजून पैसे दिलेले नाहीत. गुंतवणुकीपूर्वी तपासा.",
    },
    1: {
        "en": "Stage 1 - Payout received. Treat it as possible bait, not proof. Do not increase your deposit until the checks below pass.",
        "kn": "ಹಂತ 1 — ಪಾವತಿ ಬಂದಿದೆ. ಇದು ನಂಬಿಕೆ ಗಳಿಸುವ ಆಮಿಷವಾಗಿರಬಹುದು, ಸಾಬೀತಲ್ಲ. ಪರಿಶೀಲನೆ ಮುಗಿಯುವವರೆಗೆ ಹೂಡಿಕೆ ಹೆಚ್ಚಿಸಬೇಡಿ.",
        "mr": "टप्पा 1 — परतावा मिळाला आहे. हा विश्वास मिळवण्यासाठीचे आमिष असू शकतो, पुरावा नाही. तपासणी पूर्ण होईपर्यंत गुंतवणूक वाढवू नका.",
    },
    2: {
        "en": "Stage 2 - Trust-building pattern confirmed. Do not increase your deposit.",
        "kn": "ಹಂತ 2 — ನಂಬಿಕೆ ಕಟ್ಟುವ ಮಾದರಿ ದೃಢಪಟ್ಟಿದೆ. ನಿಮ್ಮ ಹೂಡಿಕೆಯನ್ನು ಹೆಚ್ಚಿಸಬೇಡಿ.",
        "mr": "टप्पा 2 — विश्वास निर्माण करण्याचा नमुना निश्चित झाला आहे. तुमची गुंतवणूक वाढवू नका.",
    },
    3: {
        "en": "Stage 3 - Withdrawal friction. Do not pay any more fees or taxes. Report now.",
        "kn": "ಹಂತ 3 — ಹಣ ಹಿಂಪಡೆಯಲು ಅಡ್ಡಿ. ಇನ್ನಷ್ಟು ಶುಲ್ಕ ಪಾವತಿಸಬೇಡಿ. ಈಗಲೇ ದೂರು ನೀಡಿ.",
        "mr": "टप्पा 3 — पैसे काढण्यात अडथळा. आणखी शुल्क भरू नका. आत्ताच तक्रार करा.",
    },
    4: {
        "en": "Stage 4 - The scheme appears to have exited. Call 1930 and report immediately.",
        "kn": "ಹಂತ 4 — ಯೋಜನೆ ಮುಚ್ಚಿಹೋದಂತಿದೆ. ತಕ್ಷಣ 1930 ಗೆ ಕರೆ ಮಾಡಿ ದೂರು ನೀಡಿ.",
        "mr": "टप्पा 4 — योजना बंद झाल्याचे दिसते. ताबडतोब 1930 वर तक्रार करा.",
    },
}

# Concrete next actions (English only for now).
ACTIONS = {
    0: [
        "Do not deposit yet. Ask for the entity's registration under RBI / SEBI in writing.",
        "Check the name on rbi.org.in and sebi.gov.in. If you cannot find it, treat it as unconfirmed.",
        "Remember: a promise of doubling or fixed high returns is the one warning sign that is always present.",
    ],
    1: [
        "Do not increase your deposit and do not recruit family or friends yet.",
        "Ask yourself: who pays this return? Real businesses can explain where the profit comes from. Schemes pay old members with new members' money.",
        "Check the entity on rbi.org.in and sebi.gov.in and look for reports from other participants here.",
        "If you want to test the scheme, only withdraw - do not add money.",
    ],
    2: [
        "Do not send the larger amount. Do not borrow money or take loans for it.",
        "Withdraw what you can now, while withdrawals still work.",
        "Do not pass the scheme on to relatives or neighbours - a real payout is exactly what pulls them in.",
        "Save screenshots, receipts and UPI references now. You may need them later.",
    ],
    3: [
        "Stop. Do not pay any 'tax', 'clearance' or 'security deposit' to release your money. That is a standard next step of the fraud.",
        "Call 1930 and file at cybercrime.gov.in as soon as possible - fund-freezing works best when it is fast.",
        "Do not delete chats or the app. Keep all evidence.",
        "Use the complaint packet below when you visit the police (CEN / local station).",
    ],
    4: [
        "Call 1930 and file at cybercrime.gov.in immediately.",
        "Give the police the complaint packet below with your payment references.",
        "Do not pay anyone who offers to 'recover' your money for a fee.",
        "Tell other participants you know to stop paying and to report as well.",
    ],
}

EVENT_TYPES = ["deposit", "payout", "request", "blocked", "offline"]
EVENT_LABELS = {
    "deposit": "I paid in",
    "payout": "I received a payout",
    "request": "I am being asked to pay",
    "blocked": "Withdrawal blocked / fee demanded",
    "offline": "Scheme went offline / unreachable",
}

# Words that suggest a guaranteed return.
GUARANTEE_WORDS = ["guarantee", "assured", "fixed return", "risk free", "risk-free",
                   "no risk", "100% safe", "sure profit", "fixed monthly", "double"]

PERIODS_PER_YEAR = {"day": 365, "daily": 365, "week": 52, "weekly": 52,
                    "month": 12, "monthly": 12, "year": 1, "yearly": 1,
                    "annum": 1, "annual": 1, "pa": 1}
DAYS_IN = {"day": 1, "week": 7, "month": 30, "year": 365}
UNIT = {"lakh": 1e5, "lakhs": 1e5, "lac": 1e5, "crore": 1e7, "crores": 1e7, "k": 1e3}


# ---------------------------------------------------------------- promise text

def _num(text):
    return float(text.replace(",", ""))


def analyse_promise(text):
    """Look for the promised return in the free text and judge how plausible it is.

    Returns a dict: points (0-30), annual_pct (or None), doubling (bool), notes (list).
    """
    t = (text or "").lower().replace("p.a.", "pa").replace("p.a", "pa")
    notes = []
    annual_values = []

    # 1) "4% per month", "36% annual", "2% daily"
    for m in re.finditer(
        r"(\d+(?:\.\d+)?)\s*%\s*(?:per\s+|a\s+|/\s*|every\s+)?"
        r"(day|daily|week|weekly|month|monthly|year|yearly|annum|annual|pa)\b", t):
        pct = float(m.group(1))
        per = PERIODS_PER_YEAR[m.group(2)]
        annual_values.append(pct * per)
        notes.append("%s%% %s is about %.0f%% a year (simple)" % (m.group(1), m.group(2), pct * per))

    # 2) "Rs 72 per day on Rs 2,800" or "3,000 a month for every 1 lakh"
    pat = (r"(?:₹|rs\.?|inr)?\s*([\d,]+(?:\.\d+)?)\s*(lakhs?|lac|crores?|k)?\s*"
           r"(?:/\s*|(?:per|a|each|every)\s+)(day|week|month)\s*"
           r"(?:on|for\s+every|for\s+each|for|per|against)\s*(?:an?\s+)?(?:investment\s+of\s+)?"
           r"(?:₹|rs\.?|inr)?\s*([\d,]+(?:\.\d+)?)\s*(lakhs?|lac|crores?|k)?")
    for m in re.finditer(pat, t):
        try:
            earn = _num(m.group(1)) * UNIT.get(m.group(2), 1)
            base = _num(m.group(4)) * UNIT.get(m.group(5), 1)
        except ValueError:
            continue
        if base > 0:
            per = PERIODS_PER_YEAR[m.group(3)]
            annual = earn / base * 100 * per
            annual_values.append(annual)
            notes.append("Earning %.0f per %s on %.0f is about %.0f%% a year" % (earn, m.group(3), base, annual))

    # 3) "double in 15 months", "doubled in 100 days"
    doubling = "doubl" in t
    if doubling:
        m = (re.search(r"doubl\w*[^.]{0,60}?(\d+)\s*(day|week|month|year)s?", t)
             or re.search(r"(\d+)\s*(day|week|month|year)s?[^.]{0,30}?doubl", t))
        if m:
            days = int(m.group(1)) * DAYS_IN[m.group(2)]
            if days > 0:
                annual_values.append(100.0 * 365 / days)
                notes.append("Doubling in %s %s(s) is about %.0f%% a year (simple)" %
                             (m.group(1), m.group(2), 100.0 * 365 / days))
        else:
            notes.append("Promises doubling of money (no period found)")

    annual = max(annual_values) if annual_values else None
    guaranteed = any(w in t for w in GUARANTEE_WORDS)

    # Points: higher implied return = less plausible.
    if annual is not None:
        if annual >= 100: pts = 30
        elif annual >= 36: pts = 24
        elif annual >= 15: pts = 15
        else: pts = 4
    elif doubling:
        pts = 28
    else:
        pts = 0
    if guaranteed and pts < 30:
        pts = min(30, pts + 6)
    return {"points": pts, "annual_pct": annual, "doubling": doubling,
            "guaranteed": guaranteed, "notes": notes}


# ---------------------------------------------------------------- timeline

def parse_events(raw_events, today=None):
    """Validate and clean the timeline sent by the user. Raises ValueError with a friendly message."""
    today = today or date.today()
    if not isinstance(raw_events, list):
        raise ValueError("Timeline must be a list of events.")
    if len(raw_events) > 40:
        raise ValueError("Please enter at most 40 timeline events.")
    events = []
    for i, e in enumerate(raw_events, start=1):
        if not isinstance(e, dict):
            raise ValueError("Event %d is not valid." % i)
        etype = e.get("type")
        if etype not in EVENT_TYPES:
            raise ValueError("Event %d: choose what happened." % i)
        try:
            d = datetime.strptime(str(e.get("date", "")), "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Event %d: please enter a valid date." % i)
        if d > today:
            raise ValueError("Event %d: the date is in the future." % i)
        amount = e.get("amount", 0) or 0
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValueError("Event %d: amount must be a number." % i)
        if amount < 0 or amount > 1e10:
            raise ValueError("Event %d: amount looks wrong." % i)
        if etype in ("deposit", "payout", "request") and amount <= 0:
            raise ValueError("Event %d: please enter an amount in rupees." % i)
        events.append({"date": d, "type": etype, "amount": amount, "order": i})
    events.sort(key=lambda x: (x["date"], x["order"]))
    return events


def detect_stage(events):
    """State machine. Returns (stage_id, info_dict)."""
    types = [e["type"] for e in events]
    payouts = [e for e in events if e["type"] == "payout"]
    info = {"escalation": False}

    if "offline" in types:
        return 4, info
    if "blocked" in types:
        return 3, info
    if not payouts:
        return 0, info

    first_payout = payouts[0]
    # Money asked / paid AFTER the first payout.
    later = [e for e in events if e["type"] in ("deposit", "request")
             and (e["date"], e["order"]) > (first_payout["date"], first_payout["order"])]
    prior_deposits = [e["amount"] for e in events if e["type"] == "deposit"
                      and (e["date"], e["order"]) < (first_payout["date"], first_payout["order"])]
    biggest_prior = max(prior_deposits) if prior_deposits else 0
    biggest_payout = max(p["amount"] for p in payouts)

    for e in later:
        if (biggest_prior and e["amount"] > biggest_prior * 1.5) or e["amount"] >= biggest_payout * 3:
            info["escalation"] = True
            break
    return (2 if info["escalation"] else 1), info


# ---------------------------------------------------------------- scoring

def _level(eri):
    if eri < 30: return "No strong escalation signal"
    if eri < 55: return "Elevated"
    if eri < 75: return "High"
    return "Very high"


def assess(payload, reports, register_hits, regulator, today=None):
    """Main entry point. Builds the full explainable assessment.

    payload       - cleaned dict from the web form
    reports       - dict from database.entity_summary()
    register_hits - list of matching incident rows from the register
    regulator     - dict from regulator.lookup()
    """
    today = today or date.today()
    events = parse_events(payload.get("events", []), today)
    promise = analyse_promise(payload.get("promise", ""))
    stage, sinfo = detect_stage(events)

    total_in = sum(e["amount"] for e in events if e["type"] == "deposit")
    total_back = sum(e["amount"] for e in events if e["type"] == "payout")
    requests = [e for e in events if e["type"] == "request"]
    pending = requests[-1]["amount"] if requests else 0
    payouts = [e for e in events if e["type"] == "payout"]
    last_payout = payouts[-1]["amount"] if payouts else 0

    reasons = []

    def add(title, detail, pts, source=None):
        if pts > 0:
            reasons.append({"title": title, "detail": detail, "points": round(pts, 1), "source": source})

    # 1. The promise itself
    p_detail = "; ".join(promise["notes"]) or "The promised return is described but no clear rate was found."
    if promise["points"] >= 15:
        p_detail += ". Returns this high are far above what banks or regulated deposits offer, so they cannot be sustained by a real business."
    if promise["guaranteed"]:
        p_detail += " Words like 'guaranteed' or 'double' are warning signs."
    add("High or guaranteed return promised", p_detail, promise["points"])

    # 2. Bait payout pattern
    bait = 0
    if payouts and promise["points"] >= 15:
        bait = 10
        add("A payout from an implausible scheme is bait, not proof",
            "You received %s back on %s paid in. In the reported cases the first payouts were genuinely paid "
            "from newer deposits to build trust." % (_inr(total_back), _inr(total_in) if total_in else "your deposit"),
            bait)

    # 3. Escalation ratio
    ratio = None
    if pending and last_payout:
        ratio = pending / last_payout
        if ratio >= 100: pts = 25
        elif ratio >= 20: pts = 20
        elif ratio >= 5: pts = 14
        elif ratio >= 2: pts = 8
        else: pts = 3
        add("You are being asked for far more than you received",
            "The request of %s is %.0f times your last payout of %s. In the documented cases the biggest losses "
            "came after the first small payout." % (_inr(pending), ratio, _inr(last_payout)), pts)
    elif pending and not last_payout:
        add("A payment is being requested", "You are being asked to pay %s." % _inr(pending), 5)

    # 4. Social pressure
    pressure = 0
    ref = payload.get("referral", "none")
    if ref in ("family", "friend", "colleague", "agent"):
        pressure += 5
        add("Introduced by someone you trust",
            "Many people who introduce these schemes are sincere believers who were paid. Their honesty is real; "
            "that does not make the scheme real.", 5)
    elif ref in ("group", "ad"):
        pressure += 8
        add("Found through a group or advertisement",
            "WhatsApp/Telegram groups and online ads were the entry point in several reported cases.", 8)
    if payload.get("pressured"):
        pressure += 6
        add("You are being rushed", "Limited-time offers and pressure to decide quickly are common in these schemes.", 6)
    if payload.get("borrowing"):
        pressure += 6
        add("You would borrow money for this",
            "Never borrow for a scheme that promises guaranteed returns. In reported cases people took loans or used relatives' money.", 6)
    pressure = min(pressure, 15)

    # 5. Regulator status (never reduces points)
    reg_pts = regulator.get("points", 0)
    if reg_pts:
        add("Authorisation to collect deposits: " + regulator["label"], regulator["detail"], reg_pts,
            regulator.get("source"))

    # 6. Community corroboration
    corro = 0.0
    if reports["distinct"] >= 3:
        corro += min(12, 4 * reports["weighted"])
    elif reports["distinct"] >= 1:
        corro += min(6, 2 * reports["weighted"])
    if register_hits:
        corro += 10
    corro = min(20, corro)
    if corro:
        bits = []
        if register_hits:
            bits.append("%d matching entr%s in the public incident register (alleged cases under investigation)" %
                        (len(register_hits), "y" if len(register_hits) == 1 else "ies"))
        if reports["distinct"]:
            bits.append("%d independent community report(s), recent-weighted score %.1f" %
                        (reports["distinct"], reports["weighted"]))
        add("Other people have reported this name", "; ".join(bits) + ".", corro)

    raw = sum(r["points"] for r in reasons)
    eri = min(100.0, raw)

    # Floors: later stages are never rated low, and a payout never lowers the score.
    floors = {0: 0, 1: 35, 2: 60, 3: 85, 4: 95}
    eri = max(eri, floors[stage])
    eri = int(round(eri))

    reasons.sort(key=lambda r: -r["points"])

    # Confidence: how much information we had.
    bits = 0
    if promise["annual_pct"] is not None or promise["doubling"]: bits += 1
    if len(events) >= 2: bits += 1
    if regulator.get("known"): bits += 1
    if register_hits or reports["distinct"] >= 3: bits += 1
    confidence = ["Low", "Low", "Medium", "Medium", "High"][bits]

    warnings = ["This is decision support, not financial advice. It does not name or accuse anyone."]
    if eri < 30 and stage <= 1:
        warnings.insert(0, "'No strong escalation signal' is NOT an endorsement. A scheme can look fine until the day it stops paying.")
    if stage == 1 and total_back > 0:
        warnings.insert(0, "A real payout is not evidence of a legitimate business. Early payouts are how these schemes build trust.")

    return {
        "stage": {"id": stage, "code": STAGES[stage]["code"], "name": STAGES[stage]["name"],
                  "headline": HEADLINES[stage]},
        "eri": eri,
        "level": _level(eri),
        "confidence": confidence,
        "reasons": reasons,
        "actions": ACTIONS[stage],
        "warnings": warnings,
        "money": {"total_in": total_in, "total_back": total_back, "pending_request": pending,
                  "ratio": round(ratio, 1) if ratio else None},
        "promise": {"annual_pct": promise["annual_pct"], "notes": promise["notes"]},
        "regulator": regulator,
        "reports": reports,
        "register_hits": register_hits,
        "events": [{"date": e["date"].isoformat(), "type": e["type"], "amount": e["amount"]} for e in events],
        "generated": today.isoformat(),
    }


# ---------------------------------------------------------------- helpers

def _inr(x):
    """Format a number in Indian style (lakh / crore) for readability."""
    x = float(x)
    if x >= 1e7: return "Rs %.2f crore" % (x / 1e7)
    if x >= 1e5: return "Rs %.2f lakh" % (x / 1e5)
    return "Rs {:,.0f}".format(x)


def build_packet(payload, result):
    """Plain-text complaint packet the user can copy or download (no personal identifiers)."""
    lines = []
    lines.append("COMPLAINT PREPARATION SHEET (generated by TrustCurve on %s)" % result["generated"])
    lines.append("=" * 60)
    lines.append("Scheme / entity name : %s" % (payload.get("entity") or "(not given)"))
    lines.append("How you were introduced: %s" % payload.get("referral", "not stated"))
    lines.append("Promise made to you  : %s" % ((payload.get("promise") or "(not given)").strip()[:600]))
    lines.append("")
    lines.append("TIMELINE (as entered by you)")
    for e in result["events"]:
        lines.append("  %s  %-34s %s" % (e["date"], EVENT_LABELS[e["type"]],
                                         _inr(e["amount"]) if e["amount"] else ""))
    m = result["money"]
    lines.append("")
    lines.append("Total paid in: %s | Total received back: %s" % (_inr(m["total_in"]), _inr(m["total_back"])))
    lines.append("TrustCurve stage: %s - %s | Escalation-Risk Index: %d/100 (%s)" %
                 (result["stage"]["code"], result["stage"]["name"], result["eri"], result["level"]))
    lines.append("")
    lines.append("WHAT TO DO NOW")
    lines.append("1. Call 1930 (National Cyber Crime Helpline) as early as possible.")
    lines.append("2. File online at https://cybercrime.gov.in")
    lines.append("3. Visit your local police station / Cyber Economic and Narcotics (CEN) police station with this sheet.")
    lines.append("   For large multi-victim deposit schemes in Karnataka, police may refer cases to CID. Ask the station.")
    lines.append("")
    lines.append("KEEP THESE (do not delete): UPI/bank transaction references, screenshots of chats and the app,")
    lines.append("the agent's phone number, any agreement, cheque or receipt, and names of other participants who agree to report.")
    lines.append("")
    lines.append("Possible provisions police may consider (for information only, police decide): BUDS Act 2019, ")
    lines.append("KPID Act 2004 (Karnataka), BNS 2023 section 318 (cheating), IT Act 2000 section 66D.")
    lines.append("")
    lines.append("This sheet contains no ID numbers or bank details. Add your own details when you file.")
    lines.append("This is decision support only, not legal advice. Allegations are not convictions.")
    return "\n".join(lines)
