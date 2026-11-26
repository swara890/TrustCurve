# TrustCurve
 HEAD

*"The payout is real. The proof isn't."*

A small web app that helps someone who has just received a payout from a high-return
("double your money") scheme decide whether that payout is **evidence or bait**, before they
deposit a bigger amount. Built from `PROBLEM_STATEMENT.md` as a 3rd-semester AI & ML student project.

## Run it on a Mac

1. Open **Terminal** and go into the project folder, for example:
   `cd ~/Downloads/trustcurve`
2. Check Python 3 is installed: `python3 --version` (3.8 or newer; if missing, install from python.org).
3. Start the app: `python3 app.py`
4. Open **http://localhost:8000** in Safari or Chrome.
5. Stop it with `Ctrl + C`.

No `pip install` is needed - only the Python standard library and SQLite are used.
If port 8000 is busy: `PORT=8080 python3 app.py` and open http://localhost:8080.

Run the tests: `python3 -m unittest discover -s tests -v`

## How it works (for your viva)

1. **Input** - promise text, who introduced it, and a short timeline (paid in / payout / asked to pay / blocked / offline).
2. **Stage model** (`engine.py`, `detect_stage`) - a simple state machine:
   S0 Promise -> S1 Bait payout -> S2 Escalation -> S3 Withdrawal friction -> S4 Exit.
   S2 is detected when, after the first payout, you are asked for much more than you paid before
   (over 1.5x your biggest earlier deposit) or at least 3x your biggest payout.
3. **Escalation-Risk Index 0-100** (`engine.assess`) - adds explainable points: promise plausibility,
   bait payout, ratio of the request to the last payout, social pressure, regulator status, corroboration.
4. **Promise reader** (`analyse_promise`) - regular expressions find "4% per month", "Rs 72 per day on Rs 2,800",
   "double in 15 months" and convert them to an approximate yearly return.
5. **Regulator check** (`regulator.py`) - a small dated list built from the problem statement. Unknown name = "unknown", never "safe".
6. **Community reports** (`database.py`, SQLite) - anonymous (salted hash), one report per person per scheme per type,
   max 5 per day, older reports count less (half-life 90 days), 3 different reporters needed for full weight, plus an appeal form.
7. **Complaint packet** - plain text sheet for 1930 / cybercrime.gov.in / CEN police, with no ID numbers.
8. **Safety rules built in** - a payout never lowers the score; the tool never says "safe"; every score point has a visible reason.

## Folder map

| File | Purpose |
|---|---|
| `app.py` | Web server and API (standard library) |
| `engine.py` | Stage model, risk index, promise reader, complaint packet |
| `regulator.py`, `data/regulator_list.json` | Deposit-scheme legality check |
| `register.py`, `data/incident_register.csv` | Public incident register and name matching |
| `database.py` | Community reports + appeals (SQLite file created on first run) |
| `static/` | `index.html`, `style.css`, `app.js` (the interface) |
| `tests/test_engine.py` | 21 unit tests |
| `PROGRESS.md` | Honest status list |

Decision support only - not financial or legal advice. It does not name or accuse individuals.

TrustCurve is an AI-powered trust and verification platform designed to help users evaluate the reliability, authenticity, and credibility of digital information. It aims to improve online safety by identifying potential risks and providing users with insights to make informed decisions.
18cbad95b2df5c1ea3db62182d2012d57fd4fd7e
