// Экран агентов: читает поток /api/live и рисует каждый шаг, как только он пришёл
const $ = s => document.querySelector(s);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.flat().filter(k => k != null && k !== false)); return e; };
const INDUSTRY = { low_current: "alarm and video systems", water: "water and sewerage", gas: "gas supply", hvac: "heating and ventilation", electrical: "electrical work", other: "another industry" };
const NAME = { classifier: "Classifier", scorer: "Scorer", extractor: "Extractor", quotes: "Quote check", critic: "Critic", orchestrator: "Orchestrator" };
const DOING = { classifier: "Deciding which industry this work belongs to", scorer: "Comparing the work with the company profile", extractor: "Looking for conditions and exact quotes", critic: "Checking that each condition follows from its quote" };
const ERROR = { busy: "Another run is in progress. Try again in a minute.", no_lot: "This tender is no longer in the set. Reload the page.", models: "The free models are overloaded right now.", limit: "The daily limit of free model calls is used up.", net: "The run stopped because of an error." };
const n = (k, one, many = one + "s") => `${k} ${k === 1 ? one : many}`;
const form = $("#live"), steps = $("#steps"), result = $("#result"), button = form.querySelector(".primary");
let recorded, open;

const say = (text, bad) => { $("#live-msg").textContent = text; $("#live-msg").className = "status" + (bad ? " bad" : ""); };
const reject = r => el("div", { className: "reject" }, el("strong", {}, r.planted ? "Rejected, planted by us: " : "Rejected: "), r.text, el("q", {}, r.quote), r.problem ? el("p", {}, r.problem) : null);

const TEXT = {
  classifier: e => [el("p", {}, `This is ${INDUSTRY[e.industry]}: ${e.about}.`)],
  scorer: e => [el("p", {}, `Work fit ${e.work_fit} of 10. ${e.reason}`), el("p", { className: "meta" }, `Code then adds region, amount and other rules: ${e.score} of 100${e.blocked ? ", with a blocker" : ""}.`)],
  extractor: e => [el("p", {}, e.attempt === 1 ? `Found ${n(e.count - e.planted, "condition")} with quotes.${e.planted ? ` We added ${n(e.planted, "false one")}.` : ""}` : `Second try after the objections: ${n(e.count, "condition")}.`)],
  quotes: e => [el("p", {}, `${n(e.passed, "quote")} found in the document, ${e.rejected.length} not found.`), ...e.rejected.map(reject)],
  critic: e => [el("p", {}, `Confirmed ${n(e.passed, "condition")}, rejected ${e.rejected.length}.`), ...e.rejected.map(reject)],
};

const DECISION = {
  retry: e => `Sends ${n(e.count, "rejected condition")} back to the Extractor, with the reasons. One retry is allowed.`,
  manual: e => `No retries left. Sends ${n(e.count, "condition")} to manual review.`,
  accept: e => e.critic_ran ? "Nothing left to dispute. Accepts the result and stops." : "The Critic is unavailable. Accepts conditions with a verified quote and marks the result.",
};

function draw(e) {
  if (e.step === "start") {
    say("");
    return steps.append(el("li", { className: "code" }, el("div", { className: "head" }, el("b", {}, "Tender"), el("span", {}, `${e.chars} characters in the card`)), el("p", {}, e.title), el("a", { href: e.url, target: "_blank", rel: "noopener" }, "Original on the portal")));
  }
  if (e.step === "error") { open?.classList.replace("working", "failed"); say(ERROR[e.error] || ERROR.net, true); return; }
  if (e.step === "result") return finish(e);
  if (e.state === "working") {
    open = el("li", { className: "working" }, el("div", { className: "head" }, el("b", {}, NAME[e.step]), el("span", {}, "AI agent")), el("p", { className: "meta" }, DOING[e.step]));
    return steps.append(open);
  }
  if (e.step === "orchestrator") return steps.append(el("li", { className: "orch" }, el("div", { className: "head" }, el("b", {}, NAME.orchestrator), el("span", {}, "plain code, decision")), el("p", {}, DECISION[e.action](e))));
  if (e.step === "quotes") return steps.append(el("li", { className: "code" }, el("div", { className: "head" }, el("b", {}, NAME.quotes), el("span", {}, "plain code")), TEXT.quotes(e)));
  open.className = e.state === "failed" ? "failed" : "";
  open.replaceChildren(el("div", { className: "head" }, el("b", {}, NAME[e.step]), el("span", {}, e.state === "failed" ? "no answer" : `${e.model}, ${(e.ms / 1000).toFixed(1)} s`)),
    ...(e.state === "failed" ? [el("p", {}, "All models for this agent were unavailable.")] : [e.errors?.length ? el("p", { className: "swap" }, `Replaced a model: ${e.errors.join("; ")}`) : null, ...TEXT[e.step](e)].filter(Boolean)));
}

function finish(e) {
  const missed = e.planted - e.caught;
  result.replaceChildren(...[
    el("p", { className: "verdict" }, e.planted ? (missed ? `The checks caught ${e.caught} of ${e.planted} planted conditions.` : `The checks caught both planted conditions.`) : `${n(e.facts.length, "condition")} confirmed.`),
    e.critic_ran ? null : el("p", { className: "swap" }, "The Critic did not answer, so only quotes were checked."),
    el("h3", {}, "What the contractor sees"),
    el("ul", { className: "kept" }, e.facts.map(f => el("li", {}, f.text, el("q", {}, f.quote)))),
    e.manual.length ? el("p", { className: "meta" }, `Left for manual review: ${e.manual.join(" ")}`) : null].filter(Boolean));
}

const clear = () => { steps.replaceChildren(); result.replaceChildren(); open = null; };
const busy = on => { button.disabled = on; $("#replay").disabled = on; on ? button.setAttribute("aria-busy", "true") : button.removeAttribute("aria-busy"); };

form.addEventListener("submit", async ev => {
  ev.preventDefault(); clear(); busy(true); say("Starting the agents");
  try {
    const r = await fetch("/api/live", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ lot: form.lot.value, plant: form.plant.checked, outage: form.outage.checked }) });
    if (!r.ok) throw Error((await r.json().catch(() => ({}))).error);
    const reader = r.body.pipeThrough(new TextDecoderStream()).getReader();
    for (let rest = "", x; !(x = await reader.read()).done;) { const lines = (rest + x.value).split("\n"); rest = lines.pop(); lines.forEach(l => l && draw(JSON.parse(l))); }
  } catch (e) { say(ERROR[e.message] || "No connection to the server. Try again in a minute.", true); }
  busy(false);
});

$("#replay").onclick = async () => {
  clear(); busy(true);
  for (const { wait, ...e } of recorded.events) { await new Promise(r => setTimeout(r, Math.min(wait, 2500))); draw(e); say(`Recorded run of ${recorded.date}, real answers of the agents`); }
  busy(false);
};

fetch("/static/run.json").then(r => r.ok && r.json()).then(d => { recorded = d; $("#replay").hidden = !d; }).catch(() => {});
try {
  const { lots } = await (await fetch("/api/state")).json();
  form.lot.replaceChildren(...lots.map(l => el("option", { value: l.id }, l.name)));
  const fit = lots.find(l => /сигнализац|видеонаблюд/i.test(l.name));       // демо-компания занимается слаботочными системами
  if (fit) form.lot.value = fit.id;
} catch { say("The server is waking up. Reload the page in a minute.", true); }
