const T = {
  ru: {
    tab_digest: "Найти лоты", tab_lot: "Разобрать лот", tab_check: "Проверить компанию", tab_my: "Мои лоты", lead_my: "Лоты, которые вы сохранили на сайте или в боте, и чем они закончились.",
    signin: "Войти через Telegram", signin_why: "Пароль не нужен. Мы запомним профиль и лоты, имя и телефон не храним.", signin_num: n => `Откройте бота, нажмите «Запустить» и подтвердите, что видите число ${n}. Эта страница войдёт сама.`, open_bot: "Открыть бота", logout: "Выйти", mine_none: "Пока пусто. Откройте лот и нажмите «Сохранить».", save: "Сохранить", saved_ok: "Сохранено", remove: "Убрать из списка", st: "Статус",
    st_watch: "Смотрю", st_apply: "Подаём заявку", st_won: "Выиграли", st_lost: "Проиграли", st_declined: "Отказались", e_signin: "Сначала войдите: вкладка «Мои лоты».", e_login_off: "Вход сейчас недоступен.", login_old: "Время вышло. Нажмите «Войти» ещё раз.", tab_trace: "Как ИИ принимал решения",
    profile: "Ваша компания", profile_hint: "Здесь пример. Замените его своими данными.",
    services: "Чем занимаетесь", industries: "Отрасль", home: "Где работаете",
    add: "Добавить регион", amount_min: "Сумма от, ₸", amount_max: "Сумма до, ₸", find: "Подобрать лоты",
    h_digest: "Госзакупки, которые подходят вашей компании", lead_digest: "Расскажите, чем занимаетесь. Мы отберём лоты и подскажем, что проверить до подачи заявки.",
    found: "Подходят", found_of: "из", of_lots: "лотов",
    sort: "Сначала", by_score: "подходящие", by_deadline: "срочные", by_amount: "крупные",
    v_first: "Подходит", v_check: "Возможно подходит", v_weak: "Скорее не подходит", v_skip: "Не подходит", points: n => `${n} из 100`,
    working: "Подбираем лоты. Обычно это 5-20 секунд.", none: "Подходящих лотов нет. Добавьте регион или расширьте суммы.",
    left: n => `Не успели проверить лотов: ${n}. Нажмите «Подобрать лоты» ещё раз.`,
    collected: d => `Лоты собраны ${d}.`, show_skip: n => `Показать неподходящие: ${n}`, hide_skip: "Скрыть неподходящие",
    no_region: "регион не указан", no_amount: "сумма не указана", no_due: "срок на портале", closed: "приём закрыт",
    due_h: n => `осталось ${n} ч`, due_d: d => `до ${d}`,
    why: "Почему", missing: "Проверьте до подачи", risks: "Чем рискуете", to_lot: "Показать условия", portal: "Открыть на goszakup",
    h_lot: "Что требует заказчик", lead_lot: "Выберите лот. Мы выпишем условия заказчика и к каждому покажем цитату.",
    lot: "Лот", own: "Лот с другой площадки?", own_why: "Загрузите документ заказчика, разберём его так же. Сами вы ничего не составляете.", drop: "Выбрать файл: PDF, DOCX или TXT до 10 МБ", analyse: "Показать условия",
    analysing: "Читаем документ и сверяем цитаты.", manual: "Не смогли подтвердить, проверьте сами", absent: "Об этом в документе не сказано",
    absent_note: "Требование может быть в техзадании на портале.", critic_off: "Вторая проверка не сработала. Сверьте условия с документом.",
    cut: "Документ длинный, разобрано начало.", card_off: "Карточка с портала недоступна, разобран только файл.", until: "Приём заявок до",
    k_licence: "Лицензия или допуск", k_experience: "Опыт", k_staff: "Персонал", k_equipment: "Оборудование", k_term: "Срок", k_place: "Место",
    k_payment: "Оплата и аванс", k_security: "Обеспечение", k_penalty: "Штраф", k_document: "Документ", k_scope: "Объём работ", k_other: "Прочее",
    h_check: "Надёжна ли эта компания", lead_check: "Напишите название, без БИН. Проверим, нет ли компании в реестрах недобросовестных участников закупок.",
    bin: "Название компании или БИН", pick: "Выберите компанию:", not_found: "Компания не найдена. Попробуйте часть названия или БИН. ИП по названию не ищем.", finding: "Ищем компанию.", not_listed: d => `Компаний с таким названием в реестрах недобросовестных нет, данные на ${d}. Проверьте написание. Для точной проверки введите БИН.`, copy_note: d => `Сверено с копией реестров на ${d}, записи за последние 24 месяца. Свежие данные смотрите на портале. Руководителя и учредителей проверяйте отдельно.`, customer: "Заказчик", bin_is: b => `БИН ${b}`, cc_clear: d => `Нет в реестрах недобросовестных, проверено ${d}.`, cc_listed: d => `Есть в реестре недобросовестных, проверено ${d}.`, cc_go: "Проверить сейчас", check: "Проверить", checking: "Проверяем реестры. Это может занять до 20 секунд.",
    s_listed: "Есть в реестре", s_clear: "В реестрах не найдена", s_unknown: "Автоматически проверить не удалось",
    r_none: "записей нет", r_fail: "здесь автоматически проверить нельзя", r_open: "Проверить на портале", r_rec: "запись",
    wins: (n, s) => `Побед в нашей выборке: ${n}, на ${s}.`, check_note: d => `Проверено ${d}. Руководителя и учредителей проверяйте отдельно.`,
    h_trace: "Как ИИ принимал решения", lead_trace: "Последние 60 решений: какой агент, по какому лоту и какой моделью.",
    c_agent: "Агент", c_lot: "Лот", c_status: "Результат", c_model: "Модель", c_ms: "Время, мс", ok: "готово", fail: "сбой", saved: "из сохранённого набора", empty: "Решений пока нет.",
    a_classifier: "Классификатор", a_scorer: "Оценщик", a_extractor: "Экстрактор", a_critic: "Критик",
    legal: "Это подсказка, а не юридическое заключение. Заявку подписывает и подаёт компания. Не загружайте документы с персональными данными.",
    e_profile: "Заполните услуги и отрасль.", e_amounts: "Минимальная сумма больше максимальной.", e_limit: "Дневной лимит демо исчерпан. Попробуйте завтра.",
    e_busy: "Сейчас много запросов. Повторите через минуту.", e_nothing: "Выберите лот или приложите файл.", e_file_big: "Файл больше 10 МБ.",
    e_file_bad: "Не удалось прочитать файл. Нужен PDF, DOCX или TXT с текстом, не скан.", e_no_lot: "Лот не найден. Обновите страницу.",
    e_portal: "Портал не отдал карточку лота. Выберите другой лот.", e_models: "Модели перегружены. Повторите через минуту.",
    e_bin: "В БИН должно быть 12 цифр.", e_find: "Портал не ответил. Повторите или введите БИН.", e_short: "Напишите хотя бы 3 буквы названия или БИН.", e_net: "Нет связи с сервером. Повторите через минуту.",
  },
  en: {
    tab_digest: "Find tenders", tab_lot: "Review a tender", tab_check: "Check a company", tab_my: "My tenders", lead_my: "Tenders you saved on the site or in the bot, and how they ended.",
    signin: "Sign in with Telegram", signin_why: "No password. We keep your profile and tenders, not your name or phone.", signin_num: n => `Open the bot, press Start and confirm that you see the number ${n}. This page will sign in by itself.`, open_bot: "Open the bot", logout: "Sign out", mine_none: "Nothing here yet. Open a tender and press Save.", save: "Save", saved_ok: "Saved", remove: "Remove from the list", st: "Status",
    st_watch: "Watching", st_apply: "Bidding", st_won: "Won", st_lost: "Lost", st_declined: "Declined", e_signin: "Sign in first: the My tenders tab.", e_login_off: "Sign-in is not available now.", login_old: "Time is up. Press Sign in again.", tab_trace: "How the AI decided",
    profile: "Your company", profile_hint: "A fictional example is filled in. Replace it with your own details.",
    services: "What you do, separated by commas", industries: "Industry", home: "Regions you work in",
    add: "Add a region", amount_min: "Amount from, ₸", amount_max: "Amount to, ₸", find: "Find tenders",
    h_digest: "Kazakhstan public tenders that fit your company", lead_digest: "Tell us what you do. We pick tenders and show what to check before bidding.",
    found: "Good fit:", found_of: "of", of_lots: "tenders",
    sort: "First", by_score: "best fit", by_deadline: "urgent", by_amount: "largest",
    v_first: "Good fit", v_check: "Possible fit", v_weak: "Unlikely fit", v_skip: "Not a fit", points: n => `${n} of 100`,
    working: "Agents are scoring tenders. This usually takes 5-20 seconds.", none: "No matching tenders. Add a region or widen the amounts.",
    left: n => `Not processed: ${n}. Run again, finished ones are kept.`,
    collected: d => `Tenders collected ${d}. Tender texts are in Russian, as published.`, show_skip: n => `Show ${n} that do not fit`, hide_skip: "Hide those that do not fit",
    no_region: "region not stated", no_amount: "amount not stated", no_due: "deadline on portal", closed: "closed",
    due_h: n => `${n} h left`, due_d: d => `until ${d}`,
    why: "Why this score", missing: "Check before bidding", risks: "Risks", to_lot: "Review conditions", portal: "Open on the portal",
    h_lot: "What the buyer requires", lead_lot: "One agent lists the conditions, another checks each one against the text. Without a quote from the document a condition is not shown.",
    lot: "Tender", own: "A tender from another platform?", own_why: "Upload the buyer's document and we review it the same way.", drop: "Choose a file: PDF, DOCX or TXT up to 10 MB", analyse: "Review",
    analysing: "One agent is reading, the critic is checking quotes.", manual: "Not confirmed, check yourself", absent: "Not found in the document",
    absent_note: "The requirement may be in the specification on the portal.", critic_off: "The critic did not answer. Only the presence of quotes was checked.",
    cut: "The document is long, only the beginning was read.", card_off: "The portal card is unavailable, only the file was read.", until: "Bids accepted until",
    k_licence: "Licence or permit", k_experience: "Experience", k_staff: "Staff", k_equipment: "Equipment", k_term: "Term", k_place: "Place",
    k_payment: "Payment and advance", k_security: "Security deposit", k_penalty: "Penalty", k_document: "Document", k_scope: "Scope", k_other: "Other",
    h_check: "Is this company safe to work with", lead_check: "Type a name, we find the BIN. Then we look the company up in two registers of unfair procurement participants.",
    bin: "Company name or BIN", pick: "Choose the company:", not_found: "No company found. Try part of the name or the BIN.", finding: "Looking for the company.", not_listed: d => `No company with this name in the registers as of ${d}. Check the spelling. For an exact check type the BIN.`, copy_note: d => `Checked against a copy of the registers from ${d}, entries of the last 24 months. See the portal for current data. Check the director and founders separately.`, customer: "Buyer", bin_is: b => `BIN ${b}`, cc_clear: d => `Not in the registers of unfair participants, checked ${d}.`, cc_listed: d => `Listed in a register of unfair participants, checked ${d}.`, cc_go: "Check now", check: "Check", checking: "Asking the registers.",
    s_listed: "Listed in a register", s_clear: "Not found in the registers", s_unknown: "Could not check automatically",
    r_none: "no records", r_fail: "cannot be checked automatically here", r_open: "Check on the portal", r_rec: "record",
    wins: (n, s) => `Wins in our sample: ${n}, worth ${s}.`, check_note: d => `Checked ${d}. Check the director and founders separately.`,
    h_trace: "Who decided what", lead_trace: "The last 60 agent decisions: which model answered and how long it took.",
    c_agent: "Agent", c_lot: "Tender", c_status: "Result", c_model: "Model", c_ms: "Time, ms", ok: "done", fail: "failed", saved: "from the saved set", empty: "No decisions yet.",
    a_classifier: "Classifier", a_scorer: "Scorer", a_extractor: "Extractor", a_critic: "Critic",
    legal: "This is a hint, not legal advice. The company signs and submits the bid. Do not upload documents with personal data.",
    e_profile: "Fill in services and industry.", e_amounts: "The minimum amount is above the maximum.", e_limit: "The demo's daily limit is used up. Try tomorrow.",
    e_busy: "Too many requests now. Try again in a minute.", e_nothing: "Choose a tender or attach a file.", e_file_big: "The file is over 10 MB.",
    e_file_bad: "Could not read the file. Use a PDF, DOCX or TXT with text, not a scan.", e_no_lot: "Tender not found. Reload the page.",
    e_portal: "The portal did not return this tender. Choose another one.", e_models: "The models are overloaded. Try again in a minute.",
    e_bin: "A BIN has 12 digits.", e_find: "The portal did not answer. Try again or type the BIN.", e_short: "Type at least 3 letters of the name, or the BIN.", e_net: "No connection to the server. Try again in a minute.",
  },
};
const INDUSTRY_EN = { low_current: "Alarm and video systems", water: "Water and sewerage", gas: "Gas supply", hvac: "Heating and ventilation", electrical: "Electrical work" };
const $ = s => document.querySelector(s);
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const lang = new URLSearchParams(location.search).get("lang") === "en" ? "en" : "ru";     // английский только по ссылке ?lang=en
const t = k => T[lang][k] ?? k;
let me = { signed: false, lots: [] }, polling, meta, digest, review, checked, sortBy = "score", showSkip = false;
let regions = [];
const opened = new Set();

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
  const a = tabs.find(x => x.ariaSelected === "true"), p = $(".pill"); p.hidden = !a; if (!a) return;
  p.style.width = a.offsetWidth + "px"; p.style.transform = `translateX(${a.offsetLeft}px)`;
}
function openTab(id, focus) {
  if (!["digest", "lot", "check", "my", "trace"].includes(id)) id = "digest";
  $("#p-trace").hidden = id !== "trace";
  for (const b of tabs) {
    const on = b.id === "t-" + id;
    b.ariaSelected = String(on); b.tabIndex = on || (id === "trace" && b === tabs[0]) ? 0 : -1; $("#p-" + b.id.slice(2)).hidden = !on;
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
addEventListener("hashchange", () => { openTab(location.hash.slice(1)); scrollTo(0, 0); });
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
  const add = el("select", { ariaLabel: t("add") }, el("option", { value: "" }, t("add")), ...meta.regions.filter(r => !regions.includes(r)).map(r => el("option", { value: r }, r)));
  const redraw = list => { regions = list; drawRegions(); $("#home select").focus(); };
  add.onchange = () => { if (add.value) redraw([...regions, add.value]); };
  $("#home").replaceChildren(...regions.map(r => {
    const b = el("button", { type: "button", ariaLabel: `${r}, ${lang === "ru" ? "убрать" : "remove"}` }, r);
    b.onclick = () => redraw(regions.filter(x => x !== r));
    return b;
  }), add);
}

function due(x) {
  if (!x.deadline) return el("span", { className: "due" }, t("no_due"));
  const d = almaty(x.deadline), hours = Math.floor((d - Date.now()) / 36e5);
  if (hours < 0) return el("span", { className: "due" }, t("closed"));
  return el("span", { className: "due" + (hours < 48 ? " soon" : "") }, hours < 48 ? t("due_h")(hours) : t("due_d")(day(d)));
}

const list = (title, items) => items.length ? el("div", {}, el("h3", {}, title), el("ul", {}, ...items.map(i => el("li", {}, i)))) : null;

const isMine = id => me.lots.some(l => l.id === id);
function saveButton(id) {
  const b = el("button", { type: "button", className: "text" }, t(isMine(id) ? "saved_ok" : "save"));
  b.onclick = async () => {
    if (!me.signed) { openTab("my"); scrollTo(0, 0); return; }
    if (!isMine(id)) await setStatus(id, "watch");
    b.textContent = t(isMine(id) ? "saved_ok" : "save");
  };
  return b;
}
async function setStatus(lot, status) {
  try { me.lots = (await api("my", post({ lot, status }))).lots; say("#my-msg"); } catch (e) { say("#my-msg", e.message, true); }
  drawMine();
}
function drawMine() {
  $("#signin").hidden = me.signed; $("#logout").hidden = !me.signed;
  if (!me.signed && !polling) {
    const b = el("button", { type: "button", className: "primary" }, t("signin")); b.onclick = signIn;
    $("#signin").replaceChildren(el("p", {}, t("signin_why")), b);
  }
  $("#mine").replaceChildren(...me.lots.map(x => {
    const s = el("select", { ariaLabel: t("st") }, ...["watch", "apply", "won", "lost", "declined"].map(k => el("option", { value: k }, t("st_" + k))), el("option", { value: "" }, t("remove")));
    s.value = x.status; s.onchange = () => setStatus(x.id, s.value);
    return el("li", { className: "lot mine" }, el("div", {}, el("span", { className: "name" }, x.name), el("span", { className: "meta" }, `${money(x.amount)}. `, due(x)), link(x.url, t("portal"))), s);
  }));
  if (me.signed && !me.lots.length) say("#my-msg", t("mine_none"));
}
async function signIn() {
  try {
    const { link: href, number } = await api("login", { method: "POST" });
    $("#signin").replaceChildren(el("p", {}, t("signin_num")(number)), el("a", { className: "primary", href, target: "_blank", rel: "noopener noreferrer" }, t("open_bot")));
    clearInterval(polling); const stop = Date.now() + 6e5;
    polling = setInterval(async () => {
      if (Date.now() > stop) { clearInterval(polling); polling = 0; drawMine(); return say("#my-msg", t("login_old"), true); }
      try { if (!(await api("login/check", { method: "POST" })).ok) return; } catch { return; }
      clearInterval(polling); polling = 0; say("#my-msg"); await loadMe();
    }, 3000);
  } catch (e) { say("#my-msg", e.message, true); }
}
$("#logout").onclick = async () => { try { await api("logout", { method: "POST" }); } finally { me = { signed: false, lots: [] }; say("#my-msg"); drawMine(); } };
/** Кто вошёл. Профиль с прошлого раза, в том числе из бота, подставляем в форму. */
async function loadMe() {
  try { me = await api("me"); } catch { return; }
  drawMine();
  const p = me.profile, f = $("#profile"); if (!p) return;
  f.services.value = p.services; regions = [...p.home];
  for (const i of document.querySelectorAll("#industries input")) i.checked = p.industries.includes(i.value);
  for (const n of ["amount_min", "amount_max"]) f[n].value = p[n] && p[n] < 1e12 ? new Intl.NumberFormat("ru-RU").format(p[n]) : "";
  drawRegions();
}

/** Заказчик лота: БИН берём из карточки, результат проверки готов заранее. */
function customer(x) {
  if (!x.customer) return null;
  const go = el("button", { type: "button", className: "text" }, t("cc_go"));
  go.onclick = () => { openTab("check"); scrollTo(0, 0); $("#check").bin.value = x.customer_bin; runCheck(x.customer_bin, x.customer); };
  const c = x.customer_check;
  return el("div", {}, el("h3", {}, t("customer")), el("p", {}, x.customer + (x.customer_bin ? ", " + t("bin_is")(x.customer_bin) : "")),
    el("p", { className: "meta" }, c ? t("cc_" + c.status)(day(almaty(c.at + " 12:00:00"))) + " " : "", x.customer_bin ? go : null));
}

function lotRow(x) {
  const id = "m-" + x.id, open = opened.has(x.id);
  const row = el("button", { type: "button", className: "row", ariaExpanded: String(open), "aria-controls": id },
    el("span", {}, el("span", { className: "tag" }, t("v_" + x.verdict)), el("span", { className: "points" }, t("points")(x.score)),
      el("span", { className: "name" }, x.name), el("span", { className: "meta" }, x.region || t("no_region"))),
    el("span", { className: "sum" }, money(x.amount), due(x)));
  const review = el("button", { type: "button", className: "primary" }, t("to_lot"));
  review.onclick = () => { $("#analyse").lot.value = x.id; file.value = ""; drawFile(); openTab("lot"); scrollTo(0, 0); $("#analyse").requestSubmit(); };
  const li = el("li", { className: `lot ${x.verdict}${open ? " open" : ""}` }, row, el("div", { className: "more", id }, el("div", {},
    el("div", { className: "body" },
      el("div", {}, el("h3", {}, t("why")), el("p", {}, x.blockers.join(". ") || x.reason), el("p", { className: "meta" }, x.method || "")), customer(x),
      list(t("missing"), x.missing), list(t("risks"), x.risks),
      el("div", { className: "acts" }, x.can_analyse ? review : null, saveButton(x.id), link(x.url, t("portal")))))));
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
function drawFound() {
  const h = $("#found"), good = digest.items.filter(x => x.verdict === "first" || x.verdict === "check").length;
  if (!h.children.length) h.append(t("found") + " ", el("b", {}, "0"), ` ${t("found_of")} `, el("b", {}, "0"), " " + t("of_lots"));
  const [a, b] = h.querySelectorAll("b"); count(a, good); count(b, digest.seen);
}

$("#profile").onsubmit = e => {
  e.preventDefault(); const f = e.target, num = v => Number(String(v).replace(/[^\d]/g, "")) || 0;
  const again = !!digest;
  submit(f, "#digest-msg", t("working"), async () => {
    if (!digest) $("#lots").replaceChildren(...[1, 2, 3, 4].map(() => el("li", { className: "wait" }, el("i"), el("i"))));
    try {
      const profile = { services: f.services.value, industries: [...f.querySelectorAll("#industries input:checked")].map(i => i.value),
        home: regions, amount_min: num(f.amount_min.value), amount_max: num(f.amount_max.value) || 1e12 };
      digest = await api("digest", post(profile));
      if (me.signed) api("profile", post(profile)).catch(() => {});
    } catch (err) { if (!digest) $("#lots").replaceChildren(); throw err; }
    drawFound(); drawLots();
    if (again && matchMedia("(max-width: 900px)").matches) $("#found").scrollIntoView({ behavior: calm.matches ? "auto" : "smooth" });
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
$("#analyse").lot.onchange = () => { file.value = ""; drawFile(); };      // выбрали лот, значит разбираем его, а не прежний файл
drop.ondragover = e => { e.preventDefault(); drop.classList.add("over"); };
drop.ondragleave = () => drop.classList.remove("over");
drop.ondrop = e => { e.preventDefault(); drop.classList.remove("over"); if (e.dataTransfer.files.length) { file.files = e.dataTransfer.files; drawFile(); } };

$("#analyse").onsubmit = e => {
  e.preventDefault(); const f = e.target;
  submit(f, "#lot-msg", t("analysing"), async () => {
    if (file.files[0]?.size > 10 * 1024 * 1024) throw new Error(t("e_file_big"));
    review = null; $("#lot-out").replaceChildren();
    const body = new FormData(); if (file.files[0]) body.append("file", file.files[0]); else body.append("lot", f.lot.value);
    review = await api("analyse", { method: "POST", body }); say("#lot-msg"); drawReview();
  });
};
function drawReview() {
  const r = review, warn = [r.portal_failed && t("card_off"), !r.critic_ran && t("critic_off"), r.truncated && t("cut")].filter(Boolean);
  const facts = r.facts.map((f, i) => { const d = el("div", { className: "fact in" }, el("div", {}, el("small", {}, t("k_" + f.kind)), f.text), el("q", {}, f.quote)); d.style.animationDelay = i * 40 + "ms"; return d; });
  $("#lot-out").replaceChildren(...[
    el("div", {}, el("p", { className: "summary" }, r.summary), r.lot ? el("p", { className: "meta" },
      r.lot.deadline ? `${t("until")} ${moment(almaty(r.lot.deadline))}. ` : "", link(r.lot.url, t("portal"))) : null),
    r.lot ? customer(r.lot) : null,
    warn.length ? el("p", { className: "msg err" }, warn.join(" ")) : null,
    facts.length ? el("div", { className: "facts" }, ...facts) : null,
    list(t("manual"), r.manual.map(f => f.text)),
    r.absent.length ? el("div", {}, el("h3", {}, t("absent")), el("p", {}, r.absent.map(k => t("k_" + k)).join(", ") + ". " + t("absent_note"))) : null,
  ].filter(Boolean));
}

$("#check").onsubmit = e => {
  e.preventDefault(); const q = e.target.bin.value.trim(), digits = q.replace(/\D/g, "");
  if (/^[\d\s-]+$/.test(q)) return digits.length === 12 ? runCheck(digits) : say("#check-msg", t("e_bin"), true);
  if (q.length < 3) return say("#check-msg", t("e_short"), true);
  submit(e.target, "#check-msg", t("finding"), async () => {
    checked = null; $("#check-out").replaceChildren(); $("#companies").replaceChildren();
    const { found, copy } = await api("company", post({ name: q }));
    say("#check-msg", found.length ? t("pick") : copy ? t("not_listed")(day(almaty(copy + " 12:00:00"))) : t("not_found"));
    $("#companies").replaceChildren(...found.map(c => {
      const b = el("button", { type: "button" }, `${c.name}, ${t("bin_is")(c.bin)}`);
      b.onclick = () => runCheck(c.bin, c.name);
      return b;
    }));
  });
};
function runCheck(bin, name = "") {
  return submit($("#check"), "#check-msg", t("checking"), async () => {
    checked = null; $("#check-out").replaceChildren(); $("#companies").replaceChildren();
    checked = { ...await api("check", post({ bin })), name, bin }; say("#check-msg"); drawCheck();
  });
}
function drawCheck() {
  const c = checked;
  $("#check-out").replaceChildren(el("div", { className: "in" }, el("p", {}, (c.name ? c.name + ", " : "") + t("bin_is")(c.bin)), el("p", { className: "state " + c.status }, t("s_" + c.status))),
    el("ul", {}, ...c.registries.map(r => el("li", {}, r.title + ": ",
      ...(r.found === null ? [t("r_fail") + ". "] : r.found.length ? r.found.map(x => `${x.name}, ${x.number ? t("r_rec") + " " + x.number : t("r_rec")}. `) : [t("r_none") + ". "]), link(r.link, t("r_open"))))),
    el("p", { className: "note" }, (c.wins.n ? t("wins")(c.wins.n, money(c.wins.total)) + " " : "") + (c.copy ? t("copy_note")(day(almaty(c.copy + " 12:00:00"))) : t("check_note")(moment(new Date(c.at))))));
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
  s.replaceChildren(...meta.lots.map(l => el("option", { value: l.id }, `${l.name.slice(0, 90)}, ${money(l.amount)}`)));
  if (cur) s.value = cur;
  drawRegions(); drawFile();
}
document.documentElement.lang = lang;
if (lang === "en") { $("#to-trace").hidden = false; $(".brand").href = "/hackathon"; }     // журнал нужен жюри, а не клиенту
for (const e of document.querySelectorAll("[data-t]")) e.textContent = t(e.dataset.t);
openTab(location.hash.slice(1) || "digest"); drawFile(); document.fonts?.ready.then(movePill);
try {
  meta = await api("state");
  const f = $("#profile"), d = meta.demo;
  f.services.value = d.services; regions = [...d.home];
  for (const n of ["amount_min", "amount_max"]) f[n].value = new Intl.NumberFormat("ru-RU").format(d[n]);
  drawForms(); await loadMe(); f.requestSubmit();
} catch (e) { say("#digest-msg", e.message, true); }
