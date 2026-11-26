/* TrustCurve front-end. Plain JavaScript, no libraries.
   Any text typed by users is inserted with esc() so it cannot inject HTML. */

// ------------------------------------------------------------ translations
// Only the main labels are translated. Anything missing falls back to English.
// NOTE: Kannada / Marathi text is machine-drafted and needs native-speaker review.
const T = {
  en: {
    tagline: "The payout is real. The proof isn't.",
    tab_check: "Check a scheme", tab_reports: "Community reports", tab_register: "Incident register", tab_about: "How it works",
    check_title: "Got paid by a high-return scheme? Check before you deposit more.",
    check_intro: "Tell us what happened, in order. TrustCurve places the scheme on a five-stage timeline and tells you whether your payout looks like evidence or bait. We never ask for bank logins, OTPs, PAN or Aadhaar.",
    f_name: "Scheme / company name (optional)", f_ref: "Who told you about it?",
    f_promise: "What was promised to you? (copy the message if you can)", f_timeline: "What happened, in order",
    add_event: "+ Add event", f_pressured: 'I am being rushed ("limited time", "last slots")',
    f_borrow: "I would have to borrow money to pay", try_example: "Try an example:", btn_check: "Check my situation",
    rep_title: "Community reports", reg_title: "Public incident register", about_title: "Why a real payout is not proof",
    r_stage: "Your stage on the trust curve", r_eri: "Escalation-Risk Index", r_why: "Why we say this", r_next: "What to do next",
    r_money: "Money picture", r_packet: "Complaint packet", r_evidence: "Evidence", r_conf: "Confidence",
  },
  kn: {
    tagline: "ಪಾವತಿ ನಿಜ. ಆದರೆ ಅದು ಸಾಕ್ಷಿಯಲ್ಲ.",
    tab_check: "ಯೋಜನೆ ಪರಿಶೀಲಿಸಿ", tab_reports: "ಸಮುದಾಯ ವರದಿಗಳು", tab_register: "ಘಟನೆಗಳ ಪಟ್ಟಿ", tab_about: "ಇದು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ",
    check_title: "ಹೆಚ್ಚಿನ ಲಾಭದ ಯೋಜನೆಯಿಂದ ಹಣ ಬಂದಿದೆಯೇ? ಇನ್ನಷ್ಟು ಹೂಡುವ ಮೊದಲು ಪರಿಶೀಲಿಸಿ.",
    check_intro: "ಏನಾಯಿತು ಎಂದು ಕ್ರಮವಾಗಿ ತಿಳಿಸಿ. ನಿಮ್ಮ ಪಾವತಿ ಸಾಕ್ಷಿಯೋ ಆಮಿಷವೋ ಎಂದು ನಾವು ಹೇಳುತ್ತೇವೆ. ಬ್ಯಾಂಕ್ ಲಾಗಿನ್, OTP, PAN ಅಥವಾ ಆಧಾರ್ ಕೇಳುವುದಿಲ್ಲ.",
    f_name: "ಯೋಜನೆ / ಕಂಪನಿಯ ಹೆಸರು (ಐಚ್ಛಿಕ)", f_ref: "ನಿಮಗೆ ಇದನ್ನು ಯಾರು ಹೇಳಿದರು?",
    f_promise: "ನಿಮಗೆ ಏನು ಭರವಸೆ ನೀಡಲಾಯಿತು?", f_timeline: "ಏನಾಯಿತು, ಕ್ರಮವಾಗಿ",
    add_event: "+ ಘಟನೆ ಸೇರಿಸಿ", f_pressured: "ನನ್ನನ್ನು ಆತುರಪಡಿಸಲಾಗುತ್ತಿದೆ", f_borrow: "ಪಾವತಿಸಲು ನಾನು ಸಾಲ ಮಾಡಬೇಕಾಗುತ್ತದೆ",
    try_example: "ಉದಾಹರಣೆ:", btn_check: "ನನ್ನ ಪರಿಸ್ಥಿತಿ ಪರಿಶೀಲಿಸಿ",
    rep_title: "ಸಮುದಾಯ ವರದಿಗಳು", reg_title: "ಘಟನೆಗಳ ಸಾರ್ವಜನಿಕ ಪಟ್ಟಿ", about_title: "ನಿಜವಾದ ಪಾವತಿ ಏಕೆ ಸಾಕ್ಷಿಯಲ್ಲ",
    r_stage: "ನಂಬಿಕೆಯ ರೇಖೆಯಲ್ಲಿ ನಿಮ್ಮ ಹಂತ", r_eri: "ಅಪಾಯ ಸೂಚ್ಯಂಕ", r_why: "ನಾವು ಹೀಗೆ ಏಕೆ ಹೇಳುತ್ತೇವೆ", r_next: "ಮುಂದೆ ಏನು ಮಾಡಬೇಕು",
    r_money: "ಹಣದ ಚಿತ್ರ", r_packet: "ದೂರು ಪತ್ರ", r_evidence: "ಸಾಕ್ಷ್ಯ", r_conf: "ವಿಶ್ವಾಸ ಮಟ್ಟ",
  },
  mr: {
    tagline: "परतावा खरा आहे. पण तो पुरावा नाही.",
    tab_check: "योजना तपासा", tab_reports: "समुदाय अहवाल", tab_register: "घटनांची यादी", tab_about: "हे कसे काम करते",
    check_title: "जास्त परताव्याच्या योजनेतून पैसे मिळाले? आणखी गुंतवण्यापूर्वी तपासा.",
    check_intro: "काय घडले ते क्रमाने सांगा. तुमचा परतावा पुरावा आहे की आमिष, हे आम्ही सांगू. बँक लॉगिन, OTP, PAN किंवा आधार आम्ही मागत नाही.",
    f_name: "योजना / कंपनीचे नाव (ऐच्छिक)", f_ref: "तुम्हाला याबद्दल कोणी सांगितले?",
    f_promise: "तुम्हाला काय आश्वासन दिले गेले?", f_timeline: "काय घडले, क्रमाने",
    add_event: "+ घटना जोडा", f_pressured: "मला घाई करायला लावली जात आहे", f_borrow: "पैसे भरण्यासाठी मला कर्ज घ्यावे लागेल",
    try_example: "उदाहरण:", btn_check: "माझी परिस्थिती तपासा",
    rep_title: "समुदाय अहवाल", reg_title: "घटनांची सार्वजनिक यादी", about_title: "खरा परतावा पुरावा का नाही",
    r_stage: "विश्वास रेषेवर तुमचा टप्पा", r_eri: "जोखीम निर्देशांक", r_why: "आम्ही असे का म्हणतो", r_next: "पुढे काय करावे",
    r_money: "पैशांचे चित्र", r_packet: "तक्रार पत्र", r_evidence: "पुरावा", r_conf: "विश्वास पातळी",
  },
};

let lang = "en";
try { lang = localStorage.getItem("tc_lang") || "en"; } catch (e) { /* ignore */ }
const t = (k) => (T[lang] && T[lang][k]) || T.en[k] || k;

function applyLang() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  document.getElementById("lang").value = lang;
  if (lastResult) renderResult(lastResult);       // re-draw result in the new language
}

// ------------------------------------------------------------ helpers
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const inr = (x) => {
  x = Number(x) || 0;
  if (x >= 1e7) return "Rs " + (x / 1e7).toFixed(2) + " crore";
  if (x >= 1e5) return "Rs " + (x / 1e5).toFixed(2) + " lakh";
  return "Rs " + Math.round(x).toLocaleString("en-IN");
};
const todayISO = () => new Date().toISOString().slice(0, 10);
const daysAgo = (n) => { const d = new Date(); d.setDate(d.getDate() - n); return d.toISOString().slice(0, 10); };

async function api(path, body) {
  const opts = body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {};
  const res = await fetch(path, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || data.message || "Request failed");
  return data;
}

let META = null;
let lastResult = null;

// ------------------------------------------------------------ tabs
document.querySelectorAll(".tab").forEach((btn) => btn.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b === btn));
  document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === "tab-" + btn.dataset.tab));
  if (btn.dataset.tab === "register") loadRegister();
  if (btn.dataset.tab === "reports") loadReports("");
}));

$("lang").addEventListener("change", (e) => {
  lang = e.target.value;
  try { localStorage.setItem("tc_lang", lang); } catch (err) { /* ignore */ }
  applyLang();
});

// ------------------------------------------------------------ timeline rows
const EVENT_OPTIONS = [
  ["deposit", "I paid in"], ["payout", "I received a payout"], ["request", "I am being asked to pay"],
  ["blocked", "Withdrawal blocked / fee demanded"], ["offline", "Scheme went offline / unreachable"],
];

function addRow(d = "", type = "deposit", amount = "") {
  const row = document.createElement("div");
  row.className = "event-row";
  row.innerHTML =
    '<input type="date" class="e-date" max="' + todayISO() + '" value="' + esc(d) + '" aria-label="Date">' +
    '<select class="e-type" aria-label="What happened">' +
    EVENT_OPTIONS.map((o) => '<option value="' + o[0] + '"' + (o[0] === type ? " selected" : "") + ">" + o[1] + "</option>").join("") +
    "</select>" +
    '<input type="number" class="e-amount" min="0" step="any" placeholder="Amount in Rs" value="' + esc(amount) + '" aria-label="Amount in rupees">' +
    '<button type="button" class="x" aria-label="Remove event">&times;</button>';
  row.querySelector(".x").addEventListener("click", () => { row.remove(); });
  // amount is not needed for "blocked"/"offline"
  const sel = row.querySelector(".e-type");
  const amt = row.querySelector(".e-amount");
  const toggle = () => { amt.disabled = ["blocked", "offline"].includes(sel.value); if (amt.disabled) amt.value = ""; };
  sel.addEventListener("change", toggle); toggle();
  $("rows").appendChild(row);
}

function clearRows() { $("rows").innerHTML = ""; }
$("add-row").addEventListener("click", () => addRow(todayISO()));

const EXAMPLES = {
  bait: () => ({
    entity: "", referral: "group", promise: "Double your money. Guaranteed returns on every deposit.",
    rows: [[daysAgo(40), "deposit", 3500], [daysAgo(38), "payout", 1000], [daysAgo(1), "request", 500000]],
    pressured: true, borrowing: true,
  }),
  blocked: () => ({
    entity: "", referral: "friend", promise: "4% per month, withdraw any time",
    rows: [[daysAgo(90), "deposit", 50000], [daysAgo(60), "payout", 2000], [daysAgo(10), "deposit", 200000], [daysAgo(2), "blocked", ""]],
    pressured: false, borrowing: false,
  }),
  early: () => ({
    entity: "", referral: "family", promise: "Rs 3,000 a month for every Rs 1 lakh invested",
    rows: [[daysAgo(1), "request", 100000]], pressured: true, borrowing: false,
  }),
};
document.querySelectorAll("[data-example]").forEach((b) => b.addEventListener("click", () => {
  const ex = EXAMPLES[b.dataset.example]();
  $("entity").value = ex.entity; $("referral").value = ex.referral; $("promise").value = ex.promise;
  $("pressured").checked = ex.pressured; $("borrowing").checked = ex.borrowing;
  clearRows(); ex.rows.forEach((r) => addRow(...r));
}));

// ------------------------------------------------------------ run the check
$("check-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const err = $("form-error"); err.hidden = true;
  const events = [...document.querySelectorAll(".event-row")].map((r) => ({
    date: r.querySelector(".e-date").value, type: r.querySelector(".e-type").value,
    amount: r.querySelector(".e-amount").value || 0,
  }));
  if (!events.length) { err.textContent = "Please add at least one event (for example, what you paid in)."; err.hidden = false; return; }
  const payload = {
    entity: $("entity").value, promise: $("promise").value, referral: $("referral").value,
    pressured: $("pressured").checked, borrowing: $("borrowing").checked, events,
  };
  try {
    lastResult = await api("/api/assess", payload);
    lastResult._payload = payload;
    renderResult(lastResult);
    $("result").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (e) { err.textContent = e.message; err.hidden = false; }
});

// ------------------------------------------------------------ draw the result
const STAGE_NAMES = ["Promise", "Bait payout", "Escalation", "Withdrawal friction", "Exit"];
const BAR_COLOR = ["var(--s0)", "var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)"];

// The trust curve: trust rises through the bait payout, peaks at escalation, then collapses.
function trustCurveSVG(stage) {
  const xs = [50, 170, 290, 410, 530], ys = [140, 95, 30, 105, 150];
  const path = "M" + xs[0] + "," + ys[0] + " C" + (xs[0] + 60) + "," + ys[0] + " " + (xs[1] - 40) + "," + ys[1] + " " + xs[1] + "," + ys[1] +
    " S" + (xs[2] - 40) + "," + ys[2] + " " + xs[2] + "," + ys[2] + " S" + (xs[3] - 40) + "," + ys[3] + " " + xs[3] + "," + ys[3] +
    " S" + (xs[4] - 40) + "," + ys[4] + " " + xs[4] + "," + ys[4];
  let dots = "";
  xs.forEach((x, i) => {
    dots += '<circle cx="' + x + '" cy="' + ys[i] + '" r="' + (i === stage ? 9 : 4) + '" fill="' + (i === stage ? BAR_COLOR[i] : "#4a5f94") +
      '" stroke="#fff" stroke-width="' + (i === stage ? 2 : 0) + '"/>' +
      '<text x="' + x + '" y="178" text-anchor="middle">S' + i + " " + STAGE_NAMES[i] + "</text>";
  });
  return '<svg viewBox="0 0 580 190" width="100%" role="img" aria-label="Trust curve, you are at stage ' + stage + '">' +
    '<text x="6" y="14">Victim\'s trust</text><path d="' + path + '" fill="none" stroke="#4f8cff" stroke-width="3" stroke-linecap="round"/>' + dots + "</svg>";
}

function renderResult(r) {
  const s = r.stage;
  const headline = s.headline[lang] || s.headline.en;
  const m = r.money;
  const maxMoney = Math.max(m.total_in, m.total_back, m.pending_request, 1);
  const bar = (label, val, color) =>
    '<div class="bar-line">' + esc(label) + ": <b>" + inr(val) + '</b><div class="meter"><i style="width:' +
    Math.max(val ? 2 : 0, (val / maxMoney) * 100) + "%;--bar:" + color + '"></i></div></div>';

  let html = '<div class="stage-banner bg-s' + s.id + '"><div class="stage-code">' + esc(s.code + " " + s.name.toUpperCase()) + "</div><h2>" + esc(headline) + "</h2></div>";

  // warnings first so they are not missed
  html += r.warnings.map((w) => '<div class="warn">' + esc(w) + "</div>").join("");

  html += '<div class="card"><h3>' + t("r_stage") + "</h3>" + trustCurveSVG(s.id) +
    '<div class="stepper">' + STAGE_NAMES.map((n, i) => '<div class="' + (i === s.id ? "on" : i < s.id ? "past" : "") + '">S' + i + "<br>" + esc(n) + "</div>").join("") + "</div></div>";

  html += '<div class="card"><div class="eri-row"><h3 style="margin:0">' + t("r_eri") + '</h3><span class="eri-num">' + r.eri +
    '<small>/100</small></span></div><div class="meter"><i style="width:' + r.eri + "%;--bar:" + BAR_COLOR[Math.min(4, Math.floor(r.eri / 25))] + '"></i></div>' +
    '<p style="margin:8px 0 0"><span class="pill">' + esc(r.level) + '</span> <span class="pill">' + t("r_conf") + ": " + esc(r.confidence) + "</span></p></div>";

  html += '<div class="card bars"><h3>' + t("r_money") + "</h3>" + bar("Paid in", m.total_in, "var(--accent)") + bar("Received back", m.total_back, "var(--s0)") +
    (m.pending_request ? bar("Being asked to pay now", m.pending_request, "var(--s3)") : "") +
    (m.ratio ? '<p class="muted">The request is about <b>' + m.ratio + "x</b> your last payout.</p>" : "") + "</div>";

  html += '<div class="card"><h3>' + t("r_why") + "</h3>" + (r.reasons.length ? r.reasons.map((x) =>
    '<div class="reason"><b>' + esc(x.title) + " (+" + x.points + ")</b>" + esc(x.detail) +
    (x.source ? ' <small>- <a href="' + esc(x.source) + '" target="_blank" rel="noopener">source</a></small>' : "") + "</div>").join("") :
    "<p>No specific warning signs were found in what you entered. That is not an endorsement.</p>") + "</div>";

  // evidence: regulator + corroboration
  const reg = r.regulator;
  let ev = "<p><b>Authorisation check:</b> " + esc(reg.label) + ". " + esc(reg.detail) +
    (reg.source ? ' <a href="' + esc(reg.source) + '" target="_blank" rel="noopener">source</a>' : "") +
    ' <small class="muted">(curated list dated ' + esc(reg.checked_on_list_dated) + ")</small></p>";
  ev += "<p><b>Community reports:</b> " + r.reports.distinct + " independent report(s)" + (r.reports.latest ? ", latest " + esc(r.reports.latest) : "") + ".</p>";
  if (r.register_hits.length) {
    ev += "<p><b>Public incident register:</b></p><ul>" + r.register_hits.map((h) =>
      "<li>" + esc(h.id) + " " + esc(h.scheme) + " (" + esc(h.place) + (h.year ? ", " + esc(h.year) : "") + ") - " + esc(h.summary) +
      (h.url ? ' <a href="' + esc(h.url) + '" target="_blank" rel="noopener">source</a>' : "") + "</li>").join("") + "</ul>";
  }
  html += '<div class="card"><h3>' + t("r_evidence") + "</h3>" + ev + "</div>";

  html += '<div class="card"><h3>' + t("r_next") + '</h3><ul class="actions">' + r.actions.map((a) => "<li>" + esc(a) + "</li>").join("") + "</ul>" +
    '<p class="muted">Already paid? Call <b>1930</b> and file at <a href="https://cybercrime.gov.in" target="_blank" rel="noopener">cybercrime.gov.in</a>.</p></div>';

  html += '<div class="card"><h3>' + t("r_packet") + '</h3><p class="muted">Contains no ID numbers or bank details. Copy it or download it and take it to the police.</p>' +
    '<textarea class="packet" id="packet" readonly>' + esc(r.packet) + '</textarea>' +
    '<div class="inline"><button class="btn ghost" id="copy-packet" type="button">Copy</button><button class="btn ghost" id="dl-packet" type="button">Download .txt</button></div></div>';

  const box = $("result"); box.innerHTML = html; box.hidden = false;
  $("copy-packet").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(r.packet); $("copy-packet").textContent = "Copied"; }
    catch (e) { $("packet").select(); document.execCommand("copy"); }
  });
  $("dl-packet").addEventListener("click", () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([r.packet], { type: "text/plain" }));
    a.download = "trustcurve_complaint_sheet.txt"; a.click(); URL.revokeObjectURL(a.href);
  });
}

// ------------------------------------------------------------ community reports
async function loadReports(entity) {
  const data = await api("/api/reports?entity=" + encodeURIComponent(entity));
  const s = data.summary;
  $("report-summary").innerHTML = s ? '<p class="warn">' + s.distinct + " independent reporter(s) for this name. " +
    (s.distinct < 3 ? "Fewer than 3 reporters - treat as an early, weak signal." : "3 or more reporters - this counts as corroborated.") + "</p>" : "";
  $("report-list").innerHTML = data.reports.length ? data.reports.map((r) =>
    '<div class="report"><b>' + esc(r.entity_name) + "</b> - " + esc(r.type_label) + ' <span class="pill">' + esc(r.date) + "</span> " +
    '<span class="pill">weight ' + r.weight + "</span>" + (r.note ? "<br><small class='muted'>" + esc(r.note) + "</small>" : "") + "</div>").join("")
    : '<p class="muted">No community reports yet.</p>';
}
$("search-form").addEventListener("submit", (e) => { e.preventDefault(); loadReports($("search-entity").value.trim()); });
$("search-all").addEventListener("click", () => { $("search-entity").value = ""; loadReports(""); });

function showMsg(id, text, ok) { const el = $(id); el.textContent = text; el.className = "msg" + (ok ? "" : " bad"); el.hidden = false; }
$("report-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/report", { entity: $("r-entity").value, type: $("r-type").value, date: $("r-date").value, note: $("r-note").value });
    showMsg("report-msg", res.message, true); $("r-note").value = "";
    loadReports($("r-entity").value.trim());
  } catch (err) { showMsg("report-msg", err.message, false); }
});
$("appeal-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await api("/api/appeal", { entity: $("a-entity").value, message: $("a-msg").value });
    showMsg("appeal-msg", res.message, true); $("a-msg").value = "";
  } catch (err) { showMsg("appeal-msg", err.message, false); }
});

// ------------------------------------------------------------ incident register
let REG = null;
async function loadRegister() {
  if (!REG) { REG = await api("/api/register"); }
  $("reg-stats").textContent = REG.stats.documented + " documented incidents + " + REG.stats.illustrative + " clearly labelled illustrative row.";
  drawRegister();
}
function drawRegister() {
  const q = $("reg-filter").value.toLowerCase(), st = $("reg-stage").value;
  const rows = REG.rows.filter((r) => (!st || r.stage === st) &&
    (!q || (r.scheme + " " + r.place + " " + r.summary + " " + r.kind).toLowerCase().includes(q)));
  $("reg-table").querySelector("tbody").innerHTML = rows.map((r) =>
    "<tr><td>" + esc(r.id) + "</td><td><b>" + esc(r.scheme) + "</b><br><small class='muted'>" + esc(r.summary) + "</small>" +
    (r.documented !== "yes" ? " <span class='pill'>illustrative - not a police case</span>" : "") + "</td><td>" + esc(r.place) + "</td><td>" + esc(r.year) +
    "</td><td>" + esc(r.amount) + "</td><td>" + esc(r.stage || "-") + "</td><td>" +
    (r.url ? '<a href="' + esc(r.url) + '" target="_blank" rel="noopener">' + esc(r.quality) + "</a>" : esc(r.quality)) + "</td></tr>").join("") ||
    '<tr><td colspan="7" class="muted">No matches.</td></tr>';
}
$("reg-filter").addEventListener("input", () => REG && drawRegister());
$("reg-stage").addEventListener("change", () => REG && drawRegister());

// ------------------------------------------------------------ start-up
(async function init() {
  addRow(todayISO());
  $("r-date").max = todayISO(); $("r-date").value = todayISO();
  try {
    META = await api("/api/meta");
    $("r-type").innerHTML = Object.entries(META.report_types).map(([k, v]) => '<option value="' + k + '">' + esc(v) + "</option>").join("");
    $("laws").innerHTML = META.laws.map((l) => "<li><b>" + esc(l.name) + "</b> - " + esc(l.use) + "</li>").join("");
  } catch (e) { /* page still works for the check form */ }
  applyLang();
})();
