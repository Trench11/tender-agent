const T = {
  ru: {
    tab_digest: "Подборка", tab_lot: "Разбор", tab_check: "Проверка", tab_trace: "Журнал",
    profile: "Ваша компания", profile_hint: "Сейчас заполнен вымышленный пример. Впишите свои данные.",
    services: "Что вы делаете, через запятую", industries: "Отрасль", home: "Работаете в регионах", travel: "Готовы выезжать",
    add: "Добавить регион", amount_min: "Сумма от, ₸", amount_max: "Сумма до, ₸", find: "Подобрать лоты",
    h_digest: "Лоты госзакупок под вашу компанию", seen: "просмотрено", fit: "вашей отрасли", go: "смотреть первыми",
    sort: "Сначала", by_score: "подходящие", by_deadline: "срочные", by_amount: "крупные",
    v_first: "Смотреть первым", v_check: "Проверить", v_weak: "Слабое совпадение", v_skip: "Не подходит",
    working: "Агенты оценивают лоты. Обычно это 5-20 секунд.", none: "Подходящих лотов нет. Добавьте регион или расширьте суммы.",
    left: n => `Не обработано лотов: ${n}. Запустите ещё раз, готовое не пересчитывается.`,
    collected: d => `Лоты собраны ${d}.`, show_skip: n => `Показать неподходящие: ${n}`, hide_skip: "Скрыть неподходящие",
    no_region: "регион не указан", no_amount: "сумма не указана", no_due: "срок на портале", closed: "приём закрыт",
    due_h: n => `осталось ${n} ч`, due_d: d => `до ${d}`,
    why: "Почему такая оценка", missing: "Проверить до подачи", risks: "Риски", to_lot: "Разобрать условия", portal: "Открыть на портале",
    h_lot: "Что требует заказчик", lead_lot: "Один агент выписывает условия, второй сверяет каждое с текстом. Без цитаты из документа условие не показываем.",
    lot: "Лот", no_lot: "Без лота, только файл", drop: "Техзадание, если есть: PDF, DOCX или TXT до 10 МБ", analyse: "Разобрать",
    analysing: "Агент читает документ, критик сверяет цитаты.", manual: "Не подтвердилось, проверьте сами", absent: "В документе не найдено",
    absent_note: "Требование может быть в техзадании на портале.", critic_off: "Критик не ответил. Проверено только, что цитаты есть в документе.",
    cut: "Документ длинный, разобрано начало.", card_off: "Карточка с портала недоступна, разобран только файл.", until: "Приём заявок до",
    made: (m, n) => `Модели: ${m}. Проходов: ${n}.`,
    k_licence: "Лицензия или допуск", k_experience: "Опыт", k_staff: "Персонал", k_equipment: "Оборудование", k_term: "Срок", k_place: "Место",
    k_payment: "Оплата и аванс", k_security: "Обеспечение", k_penalty: "Штраф", k_document: "Документ", k_scope: "Объём работ", k_other: "Прочее",
    h_check: "Можно ли работать с этой компанией", lead_check: "Ищем компанию в двух реестрах недобросовестных участников закупок.",
    bin: "БИН, 12 цифр", check: "Проверить", checking: "Запрашиваем реестры.",
    s_listed: "Есть в реестре", s_clear: "В реестрах не найдена", s_unknown: "Автоматически проверить не удалось",
    r_none: "записей нет", r_fail: "портал не ответил нашему серверу", r_open: "Проверить на портале", r_rec: "запись",
    wins: (n, s) => `Побед в нашей выборке: ${n}, на ${s}.`, check_note: d => `Проверено ${d}. Руководителя и учредителей проверяйте отдельно.`,
    h_trace: "Кто что решил", lead_trace: "Последние 60 решений агентов: какая модель отвечала и сколько это заняло.",
    c_agent: "Агент", c_lot: "Лот", c_status: "Результат", c_model: "Модель", c_ms: "Время, мс", ok: "готово", fail: "сбой", saved: "из сохранённого набора", empty: "Решений пока нет.",
    a_classifier: "Классификатор", a_scorer: "Оценщик", a_extractor: "Экстрактор", a_critic: "Критик",
    legal: "Это подсказка, а не юридическое заключение. Заявку подписывает и подаёт компания. Не загружайте документы с персональными данными.",
    e_profile: "Заполните услуги и отрасль.", e_amounts: "Минимальная сумма больше максимальной.", e_limit: "Дневной лимит демо исчерпан. Попробуйте завтра.",
    e_busy: "Сейчас много запросов. Повторите через минуту.", e_nothing: "Выберите лот или приложите файл.", e_file_big: "Файл больше 10 МБ.",
    e_file_bad: "Не удалось прочитать файл. Нужен PDF, DOCX или TXT с текстом, не скан.", e_no_lot: "Лот не найден. Обновите страницу.",
    e_portal: "Портал не отдал карточку лота. Выберите другой лот или приложите техзадание.", e_models: "Модели перегружены. Повторите через минуту.",
    e_bin: "В БИН должно быть 12 цифр.", e_net: "Нет связи с сервером. Повторите через минуту.",
  },
  en: {
    tab_digest: "Tenders", tab_lot: "Review", tab_check: "Check", tab_trace: "Log",
    profile: "Your company", profile_hint: "A fictional example is filled in. Replace it with your own details.",
    services: "What you do, separated by commas", industries: "Industry", home: "Regions you work in", travel: "Will travel to",
    add: "Add a region", amount_min: "Amount from, ₸", amount_max: "Amount to, ₸", find: "Find tenders",
    h_digest: "Kazakhstan public tenders that fit your company", seen: "reviewed", fit: "in your industry", go: "to look at first",
    sort: "First", by_score: "best fit", by_deadline: "urgent", by_amount: "largest",
    v_first: "Look at first", v_check: "Check", v_weak: "Weak match", v_skip: "Not a fit",
    working: "Agents are scoring tenders. This usually takes 5-20 seconds.", none: "No matching tenders. Add a region or widen the amounts.",
    left: n => `Not processed: ${n}. Run again, finished ones are kept.`,
    collected: d => `Tenders collected ${d}. Tender texts are in Russian, as published.`, show_skip: n => `Show ${n} that do not fit`, hide_skip: "Hide those that do not fit",
    no_region: "region not stated", no_amount: "amount not stated", no_due: "deadline on portal", closed: "closed",
    due_h: n => `${n} h left`, due_d: d => `until ${d}`,
    why: "Why this score", missing: "Check before bidding", risks: "Risks", to_lot: "Review conditions", portal: "Open on the portal",
    h_lot: "What the buyer requires", lead_lot: "One agent lists the conditions, another checks each one against the text. Without a quote from the document a condition is not shown.",
    lot: "Tender", no_lot: "No tender, file only", drop: "Specification, if you have it: PDF, DOCX or TXT up to 10 MB", analyse: "Review",
    analysing: "One agent is reading, the critic is checking quotes.", manual: "Not confirmed, check yourself", absent: "Not found in the document",
    absent_note: "The requirement may be in the specification on the portal.", critic_off: "The critic did not answer. Only the presence of quotes was checked.",
    cut: "The document is long, only the beginning was read.", card_off: "The portal card is unavailable, only the file was read.", until: "Bids accepted until",
    made: (m, n) => `Models: ${m}. Passes: ${n}.`,
    k_licence: "Licence or permit", k_experience: "Experience", k_staff: "Staff", k_equipment: "Equipment", k_term: "Term", k_place: "Place",
    k_payment: "Payment and advance", k_security: "Security deposit", k_penalty: "Penalty", k_document: "Document", k_scope: "Scope", k_other: "Other",
    h_check: "Is this company safe to work with", lead_check: "We look it up in two registers of unfair procurement participants.",
    bin: "Company BIN, 12 digits", check: "Check", checking: "Asking the registers.",
    s_listed: "Listed in a register", s_clear: "Not found in the registers", s_unknown: "Could not check automatically",
    r_none: "no records", r_fail: "the portal did not answer our server", r_open: "Check on the portal", r_rec: "record",
    wins: (n, s) => `Wins in our sample: ${n}, worth ${s}.`, check_note: d => `Checked ${d}. Check the director and founders separately.`,
    h_trace: "Who decided what", lead_trace: "The last 60 agent decisions: which model answered and how long it took.",
    c_agent: "Agent", c_lot: "Tender", c_status: "Result", c_model: "Model", c_ms: "Time, ms", ok: "done", fail: "failed", saved: "from the saved set", empty: "No decisions yet.",
    a_classifier: "Classifier", a_scorer: "Scorer", a_extractor: "Extractor", a_critic: "Critic",
    legal: "This is a hint, not legal advice. The company signs and submits the bid. Do not upload documents with personal data.",
    e_profile: "Fill in services and industry.", e_amounts: "The minimum amount is above the maximum.", e_limit: "The demo's daily limit is used up. Try tomorrow.",
    e_busy: "Too many requests now. Try again in a minute.", e_nothing: "Choose a tender or attach a file.", e_file_big: "The file is over 10 MB.",
    e_file_bad: "Could not read the file. Use a PDF, DOCX or TXT with text, not a scan.", e_no_lot: "Tender not found. Reload the page.",
    e_portal: "The portal did not return this tender. Choose another or attach the specification.", e_models: "The models are overloaded. Try again in a minute.",
    e_bin: "A BIN has 12 digits.", e_net: "No connection to the server. Try again in a minute.",
  },
};
const INDUSTRY_EN = { low_current: "Alarm and video systems", water: "Water and sewerage", gas: "Gas supply" };
const $ = s => document.querySelector(s);
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let lang = "ru";
try { lang = localStorage.getItem("lang") || (navigator.language.match(/^(ru|kk)/) ? "ru" : "en"); } catch {}
if (!T[lang]) lang = "ru";
const t = k => T[lang][k] ?? k;
let meta, digest, review, checked, sortBy = "score", showSkip = false;
const region = { home: [], travel: [] }, opened = new Set();

/** Тексты лотов и ответы моделей чужие, поэтому только textContent, без innerHTML. */
function el(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k in e ? e[k] = v : e.setAttribute(k, v);
  e.append(...kids.filter(k => k != null && k !== ""));
  return e;
}
const link = (href, text) => /^https:\/\/([a-z0-9]+\.)?goszakup\.gov\.kz\//.test(href)
  ? el("a", { href, target: "_blank", rel: "noopener noreferrer" }, text) : el("span", {}, text);
const money = n => n ? new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 }).format(n) + " ₸" : t("no_amount");
const day = d => new Intl.DateTimeFormat(lang === "ru" ? "ru-RU" : "en-GB", { day: "numeric", month: "long", timeZone: "Asia/Almaty" }).format(d);
const moment = d => new Intl.DateTimeFormat(lang === "ru" ? "ru-RU" : "en-GB", { day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", timeZone: "Asia/Almaty" }).format(d);
const almaty = s => new Date(s.replace(" ", "T") + "+05:00");
const say = (id, text = "", err = false) => { const m = $(id); m.textContent = text; m.classList.toggle("err", err); };

async function api(path, options) {
  let r, data;
  try { r = await fetch("/api/" + path, options); data = await r.json(); } catch { throw new Error(t("e_net")); }
  if (!r.ok) throw new Error(T[lang]["e_" + data.error] || t("e_net"));
  return data;
}
const post = body => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

/** Одна отправка за раз: кнопка занята, ошибка видна рядом с формой. */
async function submit(form, msg, waiting, work) {
  const b = form.querySelector(".primary");
  if (b.getAttribute("aria-busy") === "true") return;
  b.setAttribute("aria-busy", "true"); say(msg, waiting);
  try { await work(); } catch (e) { say(msg, e.message, true); } finally { b.removeAttribute("aria-busy"); }
}

// Вкладки: подсветка едет к выбранной, меняя место и ширину
const tabs = [...document.querySelectorAll("[role=tab]")];
function movePill() {
  const a = tabs.find(x => x.ariaSelected === "true"); if (!a) return;
  const p = $(".pill"); p.style.width = a.offsetWidth + "px"; p.style.transform = `translateX(${a.offsetLeft}px)`;
}
function openTab(id, focus) {
  if (!tabs.some(b => b.id === "t-" + id)) id = "digest";
  for (const b of tabs) {
    const on = b.id === "t-" + id;
    b.ariaSelected = String(on); b.tabIndex = on ? 0 : -1; $("#p-" + b.id.slice(2)).hidden = !on;
    if (on && focus) b.focus();
  }
  movePill(); history.replaceState(null, "", "#" + id);
  if (id === "trace") loadTrace();
}
tabs.forEach((b, i) => {
  b.onclick = () => openTab(b.id.slice(2));
  b.onkeydown = e => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (step) openTab(tabs[(i + step + tabs.length) % tabs.length].id.slice(2), true);
  };
});
new ResizeObserver(movePill).observe($(".tabs"));

/** Число досчитывается до значения; новый запуск продолжает с того, что видно сейчас. */
function count(e, to) {
  cancelAnimationFrame(e._f);
  const from = +e.textContent || 0, start = performance.now();
  if (calm.matches || from === to) { e.textContent = to; return; }
  const step = now => {
    const p = Math.min(1, (now - start) / 600);
    e.textContent = Math.round(from + (to - from) * (1 - (1 - p) ** 3));
    if (p < 1) e._f = requestAnimationFrame(step);
  };
  e._f = requestAnimationFrame(step);
}

function drawRegions() {
  for (const k of ["home", "travel"]) {
    const free = meta.regions.filter(r => !region.home.includes(r) && !region.travel.includes(r));
    const add = el("select", { ariaLabel: t(k) + ": " + t("add") }, el("option", { value: "" }, t("add")), ...free.map(r => el("option", { value: r }, r)));
    add.onchange = () => { if (add.value) { region[k].push(add.value); drawRegions(); $("#" + k + " select").focus(); } };
    $("#" + k).replaceChildren(...region[k].map(r => {
      const b = el("button", { type: "button", ariaLabel: `${r}, ${lang === "ru" ? "убрать" : "remove"}` }, r);
      b.onclick = () => { region[k] = region[k].filter(x => x !== r); drawRegions(); $("#" + k + " select").focus(); };
      return b;
    }), add);
  }
}

function due(x) {
  if (!x.deadline) return el("span", { className: "due" }, t("no_due"));
  const d = almaty(x.deadline), hours = Math.floor((d - Date.now()) / 36e5);
  if (hours < 0) return el("span", { className: "due" }, t("closed"));
  return el("span", { className: "due" + (hours < 48 ? " soon" : "") }, hours < 48 ? t("due_h")(hours) : t("due_d")(day(d)));
}

const list = (title, items) => items.length ? el("div", {}, el("h3", {}, title), el("ul", {}, ...items.map(i => el("li", {}, i)))) : null;

function lotRow(x) {
  const id = "m-" + x.id, open = opened.has(x.id);
  const row = el("button", { type: "button", className: "row", ariaExpanded: String(open), "aria-controls": id },
    el("span", { className: "score" }, String(x.score)),
    el("span", {}, el("span", { className: "name" }, x.name), el("div", { className: "meta" },
      el("span", { className: "verdict" }, t("v_" + x.verdict)), " · " + (x.region || t("no_region")))),
    el("span", { className: "sum" }, money(x.amount), due(x)));
  const review = el("button", { type: "button", className: "primary" }, t("to_lot"));
  review.onclick = () => { $("#analyse").lot.value = x.id; openTab("lot"); scrollTo(0, 0); $("#analyse").requestSubmit(); };
  const li = el("li", { className: `lot ${x.verdict}${open ? " open" : ""}` }, row, el("div", { className: "more", id }, el("div", {},
    el("div", { className: "body" },
      el("div", {}, el("h3", {}, t("why")), el("p", {}, x.blockers.join(". ") || x.reason), el("p", { className: "meta" }, `${x.customer}. ${x.method || ""}`)),
      list(t("missing"), x.missing), list(t("risks"), x.risks),
      el("div", { className: "acts" }, x.can_analyse ? review : null, link(x.url, t("portal")))))));
  li.dataset.id = x.id;
  row.onclick = () => {
    const on = li.classList.toggle("open"); row.ariaExpanded = String(on); on ? opened.add(x.id) : opened.delete(x.id);
  };
  return li;
}

/** Строки переезжают на новые места. Замер берём с экрана, поэтому движение можно перебить на ходу. */
function drawLots() {
  const ul = $("#lots"), was = new Map([...ul.children].filter(c => c.dataset.id).map(c => [c.dataset.id, c.getBoundingClientRect().top]));
  const time = x => { const d = x.deadline ? +almaty(x.deadline) : 9e15; return d < Date.now() ? 9.1e15 : d; };
  const order = { score: (a, b) => b.score - a.score, deadline: (a, b) => time(a) - time(b), amount: (a, b) => (b.amount || 0) - (a.amount || 0) }[sortBy];
  const skip = digest.items.filter(x => x.verdict === "skip"), good = digest.items.filter(x => x.verdict !== "skip").sort(order);
  const rows = [...good, ...(showSkip ? skip.sort(order) : [])].map(lotRow);
  ul.replaceChildren(...rows);
  rows.forEach((li, i) => {
    if (calm.matches) return;
    const old = was.get(li.dataset.id);
    if (old === undefined) li.animate([{ opacity: 0, transform: "translateY(8px)" }, { opacity: 1, transform: "none" }],
      { duration: 280, delay: Math.min(i, 8) * 30, fill: "backwards", easing: "cubic-bezier(.2,.8,.2,1)" });
    else { const dy = old - li.getBoundingClientRect().top; if (dy) li.animate([{ transform: `translateY(${dy}px)` }, { transform: "none" }], { duration: 380, easing: "cubic-bezier(.3,1.1,.4,1)" }); }
  });
  $("#bar").hidden = good.length < 2;
  const b = $("#skipped"); b.hidden = !skip.length; b.textContent = showSkip ? t("hide_skip") : t("show_skip")(skip.length);
  say("#digest-msg", [good.length ? "" : t("none"), digest.left ? t("left")(digest.left) : "", digest.collected ? t("collected")(day(almaty(digest.collected + " 12:00:00"))) : ""].filter(Boolean).join(" "));
}
function drawFunnel() {
  const f = $("#funnel");
  if (!f.children.length) f.append(...["seen", "fit", "go"].map(k => el("div", { className: k }, el("b", {}, "0"), el("span"))));
  const n = { seen: digest.seen, fit: digest.fit, go: digest.items.filter(x => x.verdict === "first").length };
  for (const k in n) { const d = f.querySelector("." + k); count(d.firstChild, n[k]); d.lastChild.textContent = t(k); }
}

$("#profile").onsubmit = e => {
  e.preventDefault(); const f = e.target, num = v => Number(String(v).replace(/[^\d]/g, "")) || 0;
  submit(f, "#digest-msg", t("working"), async () => {
    if (!digest) $("#lots").replaceChildren(...[1, 2, 3, 4].map(() => el("li", { className: "wait" }, el("i"), el("i"))));
    try {
      digest = await api("digest", post({ services: f.services.value, industries: [...f.querySelectorAll("#industries input:checked")].map(i => i.value),
        home: region.home, travel: region.travel, amount_min: num(f.amount_min.value), amount_max: num(f.amount_max.value) || 1e12 }));
    } catch (err) { if (!digest) $("#lots").replaceChildren(); throw err; }
    drawFunnel(); drawLots();
  });
};
for (const n of ["amount_min", "amount_max"]) $("#profile")[n].onblur = e => {
  const v = e.target.value.replace(/[^\d]/g, ""); e.target.value = v ? new Intl.NumberFormat("ru-RU").format(v) : "";
};
$("#sort").onclick = e => {
  const by = e.target.dataset.by; if (!by || !digest) return;
  sortBy = by; for (const b of $("#sort").children) b.ariaPressed = String(b.dataset.by === by);
  drawLots();
};
$("#skipped").onclick = () => { showSkip = !showSkip; drawLots(); };

const file = $("#analyse").file, drop = $(".drop");
const drawFile = () => { const f = file.files[0]; drop.classList.toggle("has", !!f); $("#file-name").textContent = f ? f.name : t("drop"); };
file.onchange = drawFile;
drop.ondragover = e => { e.preventDefault(); drop.classList.add("over"); };
drop.ondragleave = () => drop.classList.remove("over");
drop.ondrop = e => { e.preventDefault(); drop.classList.remove("over"); if (e.dataTransfer.files.length) { file.files = e.dataTransfer.files; drawFile(); } };

$("#analyse").onsubmit = e => {
  e.preventDefault(); const f = e.target;
  submit(f, "#lot-msg", t("analysing"), async () => {
    if (file.files[0]?.size > 10 * 1024 * 1024) throw new Error(t("e_file_big"));
    review = null; $("#lot-out").replaceChildren();
    const body = new FormData(); body.append("lot", f.lot.value); if (file.files[0]) body.append("file", file.files[0]);
    review = await api("analyse", { method: "POST", body }); say("#lot-msg"); drawReview();
  });
};
function drawReview() {
  const r = review, warn = [r.portal_failed && t("card_off"), !r.critic_ran && t("critic_off"), r.truncated && t("cut")].filter(Boolean);
  const facts = r.facts.map((f, i) => { const d = el("div", { className: "fact in" }, el("div", {}, el("small", {}, t("k_" + f.kind)), f.text), el("q", {}, f.quote)); d.style.animationDelay = i * 40 + "ms"; return d; });
  $("#lot-out").replaceChildren(...[
    el("div", {}, el("p", { className: "summary" }, r.summary), r.lot ? el("p", { className: "meta" },
      r.lot.deadline ? `${t("until")} ${moment(almaty(r.lot.deadline))}. ` : "", link(r.lot.url, t("portal"))) : null),
    warn.length ? el("p", { className: "msg err" }, warn.join(" ")) : null,
    facts.length ? el("div", { className: "facts" }, ...facts) : null,
    list(t("manual"), r.manual.map(f => f.text)),
    r.absent.length ? el("div", {}, el("h3", {}, t("absent")), el("p", {}, r.absent.map(k => t("k_" + k)).join(", ") + ". " + t("absent_note"))) : null,
    el("p", { className: "note" }, t("made")([...new Set(Object.values(r.models))].join(", "), r.attempts)),
  ].filter(Boolean));
}

$("#check").onsubmit = e => {
  e.preventDefault(); const f = e.target;
  submit(f, "#check-msg", t("checking"), async () => {
    checked = null; $("#check-out").replaceChildren();
    if (f.bin.value.replace(/\D/g, "").length !== 12) throw new Error(t("e_bin"));
    checked = await api("check", post({ bin: f.bin.value })); say("#check-msg"); drawCheck();
  });
};
function drawCheck() {
  const c = checked;
  $("#check-out").replaceChildren(el("div", { className: "in" }, el("p", { className: "state " + c.status }, t("s_" + c.status))),
    el("ul", {}, ...c.registries.map(r => el("li", {}, r.title + ": ",
      ...(r.found === null ? [t("r_fail") + ". "] : r.found.length ? r.found.map(x => `${x.name}, ${t("r_rec")} ${x.number}. `) : [t("r_none") + ". "]), link(r.link, t("r_open"))))),
    el("p", { className: "note" }, (c.wins.n ? t("wins")(c.wins.n, money(c.wins.total)) + " " : "") + t("check_note")(moment(new Date(c.at)))));
}

async function loadTrace() {
  try {
    const rows = await api("trace"); say("#trace-msg", rows.length ? "" : t("empty"));
    $("#trace").replaceChildren(el("thead", {}, el("tr", {}, ...["agent", "lot", "status", "model", "ms"].map(k => el("th", { scope: "col" }, t("c_" + k))))),
      el("tbody", {}, ...rows.map(r => el("tr", {}, ...[t("a_" + r.agent), r.lot, t(r.ok ? "ok" : "fail"), r.model || t("saved"), r.ms ?? ""].map(v => el("td", {}, String(v)))))));
  } catch (e) { say("#trace-msg", e.message, true); }
}

function drawForms() {
  const on = new Set([...document.querySelectorAll("#industries input:checked")].map(i => i.value)), first = !$("#industries").children.length;
  $("#industries").replaceChildren(...meta.industries.map(i => el("label", {}, el("input", { type: "checkbox", value: i.id, checked: first ? meta.demo.industries.includes(i.id) : on.has(i.id) }),
    el("span", {}, lang === "en" ? INDUSTRY_EN[i.id] || i.title : i.title))));
  const s = $("#analyse").lot, cur = s.value;
  s.replaceChildren(...meta.lots.map(l => el("option", { value: l.id }, `${l.name.slice(0, 90)}, ${money(l.amount)}`)), el("option", { value: "" }, t("no_lot")));
  if (cur) s.value = cur;
  drawRegions(); drawFile();
}
function setLang(l) {
  lang = l; try { localStorage.setItem("lang", l); } catch {}
  document.documentElement.lang = l;
  for (const e of document.querySelectorAll("[data-t]")) e.textContent = t(e.dataset.t);
  $("#lang").textContent = l === "ru" ? "English" : "Русский"; $("#lang").lang = l === "ru" ? "en" : "ru";
  if (meta) drawForms(); else drawFile();
  if (digest) { drawFunnel(); drawLots(); }
  if (review) drawReview(); if (checked) drawCheck();
  if (!$("#p-trace").hidden) loadTrace();
  movePill();
}
$("#lang").onclick = () => setLang(lang === "ru" ? "en" : "ru");

openTab(location.hash.slice(1) || "digest"); setLang(lang); document.fonts?.ready.then(movePill);
try {
  meta = await api("state");
  const f = $("#profile"), d = meta.demo;
  f.services.value = d.services; region.home = [...d.home]; region.travel = [...d.travel];
  for (const n of ["amount_min", "amount_max"]) f[n].value = new Intl.NumberFormat("ru-RU").format(d[n]);
  drawForms(); f.requestSubmit();
} catch (e) { say("#digest-msg", e.message, true); }
