# TrustCurve - Progress (updated 10 Nov 2026)

## Completed (implemented AND tested)
- Five-stage state machine S0-S4 (unit tests for every stage) - O1
- Timeline input with validation (future dates, bad types, negative amounts rejected); no bank logins, OTPs, PAN or Aadhaar asked - O2
- Bait-payout detection and escalation ratio (e.g. Rs 3,500 in, Rs 1,000 back, Rs 5 lakh asked = 500x, Stage 2) - O3
- Promise reader for "% per month/year/day", "Rs X per day on Rs Y", "Rs X a month for every Rs 1 lakh", "double in N months" (tested)
- Escalation-Risk Index with visible reasons; payout never lowers the score; never says "safe" (tested)
- Community report store: salted-hash reporters, de-duplication, 5/day rate limit, 90-day time decay, 3-reporter threshold, appeal form (tested; HTML in notes is escaped on screen) - O4
- Incident register page with filter by text and stage; illustrative row clearly labelled and excluded from evidence (tested)
- Complaint packet (copy / download .txt) - O6
- Responsive navy/black interface, checked in headless Chrome at laptop width (full result page) and phone width (top of page)
- Works offline on localhost; no paid APIs; standard library + SQLite only
- 21 unit tests pass; live API smoke-tested (assess, report, duplicate report, appeal, bad input, path traversal blocked)

## Partially completed
- **Regulator check (O5):** works, but the curated list has only 3 entities (Shivam Associates, Apex Bizcorp, Adityaraj Capital), built from the problem statement. It is dated but NOT state-versioned. Everything else returns "unknown".
- **Languages (O7):** Kannada and Marathi cover navigation, form labels, result section titles and the five stage headlines. The reasons, next actions, register and reports are English only. All Kannada/Marathi text is machine-drafted and needs review by a native speaker.
- **Incident register:** the problem statement's Appendix A table is an empty placeholder and `INCIDENT_REGISTER.csv` was not attached, so I rebuilt the rows from section 4. The text lists 29 documented incidents plus the illustrative C12 (30 rows), while the document says "28 + 1 = 29". Amounts and years are filled only where the document states them. Stage labels exist for only 15 rows. A12 looks like a second report of A2 (Apex).
- **Confidence level:** simple rule (how many inputs were available), not statistically calibrated.
- **Phone layout:** I viewed the top of the page on a phone-width screenshot; the long result page on phone width was not visually inspected.
- **Hashed identifiers:** reporters are salted-hashed on the server from the IP address. On a shared network several people may look like one reporter.

## Not completed
- Stage-agreement / precision / false-reassurance **evaluation over the register** (problem statement section 12). Only unit-test scenarios exist.
- User comprehension test with participants (O7).
- WhatsApp/Telegram share-sheet or chatbot delivery (RQ4).
- State- and date-versioned legal rules; live RBI/SEBI lookup.
- Moderation tools for reports (no admin page to review appeals; they are only stored in the `appeals` table).
- Optional forwarded-message input.
- Accounts / login (deliberately not built).
