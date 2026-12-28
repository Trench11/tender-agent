"""Веб-интерфейс. Запуск: python app.py. Внутри те же агенты, что и в pipeline.py."""
import hashlib
import os
import threading
import time
from datetime import datetime
from pathlib import Path

import gradio as gr
import requests

import classifier
import counterparty
import critic
import db
import details
import documents
import extractor
import llm
import pipeline
import scorer
import snapshot
import trace

DAILY_RUNS = int(os.getenv("DAILY_RUNS", "150"))     # защита бесплатных лимитов на публичном сайте
MAX_LOTS = 45
HOSTED = bool(os.getenv("PORT"))
INDUSTRIES = {k: v for k, v in pipeline.load("industries.json").items() if not k.startswith("_")}
DEMO = pipeline.load("demo_company.json")
TITLES = [(v["title"], k) for k, v in INDUSTRIES.items()]
VERDICT = {"смотреть первым": "🟢", "проверить": "🟡", "слабое совпадение": "⚪", "не подавать": "🔴"}
_lock, _used = threading.Lock(), {"day": "", "n": 0}


def spend():
    """Один запуск агентов. Сверх дневного лимита отказываем, чтобы сайт не остался без моделей."""
    with _lock:
        today = f"{datetime.now():%Y-%m-%d}"
        if _used["day"] != today:
            _used.update(day=today, n=0)
        if _used["n"] >= DAILY_RUNS:
            raise gr.Error("Дневной лимит демо исчерпан, попробуйте завтра")
        _used["n"] += 1


def connect():
    con = db.connect()
    trace.init(con)
    con.execute(details.SCHEMA)
    if snapshot.PATH.exists() and not con.execute("SELECT 1 FROM lots LIMIT 1").fetchone():
        snapshot.load(con)
    return con


def lots_today(con):
    """Лоты последнего сбора: сначала те, по которым классификатор уже нашёл отрасль."""
    rows = con.execute("SELECT * FROM lots WHERE substr(last_seen,1,10)=(SELECT substr(MAX(last_seen),1,10) FROM lots) "
                       "ORDER BY first_seen DESC, lot_number").fetchall()
    known = {r["lot_number"] for r in con.execute("SELECT DISTINCT lot_number FROM lot_details")}
    return sorted(rows, key=lambda r: r["lot_number"] not in known)[:MAX_LOTS]


def make_company(services, industries, home, work, amount_min, amount_max):
    services = [s.strip()[:100] for s in (services or "").replace("\n", ",").split(",") if s.strip()][:15]
    if not services or not industries:
        raise gr.Error("Заполните услуги и отрасль")
    if not amount_max or (amount_min or 0) > amount_max:
        raise gr.Error("Проверьте суммы: минимум не может быть больше максимума")
    c = {"name": "Профиль с сайта", "industries": industries, "services": services, "home_regions": home or [],
         "work_regions": sorted(set(home or []) | set(work or [])), "amount_min": amount_min or 0,
         "amount_max": amount_max, "permits": []}
    if all(c[k] == DEMO[k] or sorted(map(str, c[k])) == sorted(map(str, DEMO[k])) for k in
           ("industries", "services", "home_regions", "work_regions")) and \
            (c["amount_min"], c["amount_max"]) == (DEMO["amount_min"], DEMO["amount_max"]):
        return {**DEMO}
    c["id"] = "web-" + hashlib.sha256(repr(sorted(c.items())).encode()).hexdigest()[:12]
    return c


def run_digest(*form):
    company = make_company(*form)
    spend()
    con = connect()
    try:
        run_id, stop = datetime.now().strftime("web-%H%M%S"), time.time() + 80
        lots = lots_today(con)
        cls, f1 = pipeline.run_agent(con, run_id, "classifier", classifier.VERSION, lots, classifier.BATCH,
                                     lambda b: classifier.classify(b, INDUSTRIES), lambda l, d: d, stop, 1)
        fit = [l for l in lots if cls.get(l["lot_number"], {}).get("industry") in company["industries"]]
        done, f2 = pipeline.run_agent(con, run_id, "scorer", f"{scorer.VERSION}:{company['id']}", fit, scorer.BATCH,
                                      lambda b: scorer.judge(b, company),
                                      lambda l, d: scorer.score(l, cls[l["lot_number"]], d, company, INDUSTRIES), stop, 1)
        rows = []
        for l in fit:
            s = done.get(l["lot_number"])
            if not s:
                continue
            d = con.execute("SELECT * FROM lot_details WHERE lot_number=?", (l["lot_number"],)).fetchone()
            deadline = None
            if d:
                s, deadline = pipeline.refine(con, l, cls[l["lot_number"]], s, company, INDUSTRIES)
            rows.append([s["score"], f"{VERDICT[s['verdict']]} {s['verdict']}", l["announce_name"],
                         scorer.money(l["amount"]) if l["amount"] else "не указана", s["region"] or "не указан",
                         deadline or "см. портал", "; ".join(s["blockers"]) or s["reason"], l["customer"], l["url"]])
        rows.sort(key=lambda r: -r[0])
        day = max((l["last_seen"] for l in lots), default="")[:10]
        msg = (f"Лоты собраны: **{day}**. Просмотрено лотов: **{len(lots)}**. По отраслям профиля: **{len(fit)}**. Оценено: **{len(rows)}**. "
               f"Сбоев: **{len(f1) + len(f2)}**.")
        if len(cls) < len(lots) or len(done) < len(fit):
            msg += " Часть лотов не обработана: модели не ответили или вышло время. Запустите ещё раз, готовое не пересчитывается."
        return msg, rows
    finally:
        con.close()


def lot_choices():
    con = connect()
    try:
        lots = lots_today(con)
        if HOSTED:      # с зарубежного хостинга портал не отвечает: показываем лоты с сохранённой карточкой
            saved = {r["lot_number"] for r in con.execute("SELECT lot_number FROM lot_details")}
            lots = [l for l in lots if l["lot_number"] in saved]
        return [(f"{l['announce_name'][:90]} ({scorer.money(l['amount'] or 0)})", l["lot_number"]) for l in lots]
    finally:
        con.close()


def md(s):
    """Тексты с портала и из файлов чужие: не даём им стать разметкой."""
    return "".join("\\" + c if c in "\\`*_{}[]<>()#+-!|~$" else c for c in str(s)).replace("\n", " ")


def run_analysis(lot_number, file):
    if not lot_number and not file:
        raise gr.Error("Выберите лот или загрузите техзадание")
    spend()
    con = connect()
    try:
        parts, head = [], ""
        if lot_number:
            lot = con.execute("SELECT * FROM lots WHERE lot_number=?", (lot_number,)).fetchone()
            if not lot:
                raise gr.Error("Лот не найден")
            try:
                d = details.get(con, lot)
                parts.append(details.as_text(d["card"]))
                head = f"**Приём заявок до:** {d['deadline'] or 'см. портал'}. [Открыть лот на портале]({lot['url']})\n\n"
            except (requests.RequestException, ValueError):
                if not file:
                    raise gr.Error("Портал сейчас не отдаёт карточку этого лота. Выберите другой лот или загрузите техзадание")
                head = "Карточку с портала получить не удалось, разобран только файл.\n\n"
        if file:
            try:
                parts.append(documents.read(file, Path(file).read_bytes()))
            except ValueError as e:
                raise gr.Error(str(e))
        run_id = datetime.now().strftime("web-%H%M%S")

        def log(agent, status, decision, res, note):
            # содержимое загруженных файлов в журнал не пишем, только факт работы
            brief = {"items": len(decision.get("facts", decision))} if decision else None
            trace.log(con, run_id, lot_number or "файл", agent, {"extractor": extractor.VERSION}.get(agent, critic.VERSION),
                      status, brief, res, note)
            con.commit()
        try:
            r = critic.analyse("\n\n".join(parts), log)
        except llm.LLMError:
            raise gr.Error("Модели сейчас перегружены. Повторите через минуту")
        out = [head + f"### Что нужно заказчику\n{md(r['summary'])}\n\n### Условия с цитатами"]
        for f in r["facts"]:
            out.append(f"- **{extractor.KINDS[f['kind']]}:** {md(f['text'])}\n  > «{md(f['quote'])}»")
        if r["manual"]:
            out.append("\n### Проверить вручную\nКритик не подтвердил эти пункты, не полагайтесь на них:")
            out += [f"- {md(f['text'])} ({md(f['problem'])})" for f in r["manual"]]
        found = {f["kind"] for f in r["facts"]}
        absent = [extractor.KINDS[k] for k in ("licence", "experience", "staff", "penalty", "security") if k not in found]
        if absent:
            out.append("\n### В документе не найдено\n" + ", ".join(absent) + ". Это не значит, что требований нет: смотрите техзадание на портале.")
        if not r["critic_ran"]:
            out.append("\n**Внимание:** критик не ответил. Проверено только, что цитаты есть в документе.")
        if r["truncated"]:
            out.append(f"\n**Внимание:** документ длинный, разобраны первые {extractor.MAX_CHARS} знаков.")
        out.append(f"\nПопыток: {r['attempts']}. Модели: " + ", ".join(f"{k}: {v}" for k, v in r["models"].items()))
        return "\n".join(out)
    finally:
        con.close()


def run_check(bin_):
    con = connect()
    try:
        r = counterparty.check(bin_, con)
    except ValueError as e:
        raise gr.Error(str(e))
    finally:
        con.close()
    out = [{"listed": "## 🔴 Есть в реестре", "clear": "## 🟢 В реестрах не найден",
            "unknown": "## 🟡 Проверить не удалось"}[r["status"]]]
    for title, found in r["registries"].items():
        if found is None:
            out.append(f"- {title}: портал не ответил серверу. [Открыть поиск по этому БИН]({r['links'][title]})")
        elif found:
            out += [f"- {title}: {md(x['name'])}, запись {md(x['number'])}. [Открыть]({x['url']})" for x in found]
        else:
            out.append(f"- {title}: записей нет")
    if r["wins"]:
        out.append(f"\nПобед в нашей выборке: {len(r['wins'])}, на {scorer.money(sum(w['amount'] or 0 for w in r['wins']))}")
    out.append(f"\nПроверено {datetime.now():%d.%m.%Y %H:%M} по БИН компании. Руководителя и учредителей проверяйте отдельно.")
    return "\n".join(out)


def show_trace():
    con = connect()
    try:
        return [[r["ts"], r["agent"], r["lot_number"], r["status"], r["model"] or "", r["ms"], (r["decision"] or "")[:200], r["note"]]
                for r in con.execute("SELECT * FROM trace ORDER BY id DESC LIMIT 100")]
    finally:
        con.close()


with gr.Blocks(title="Tender Agent", delete_cache=(600, 600)) as demo:
    gr.Markdown("# Tender Agent\nИИ-агенты находят лоты госзакупок Казахстана, оценивают их под вашу компанию и показывают, что проверить до подачи.\n\n"
                "*AI agents that find Kazakhstan public tenders, score them for a small contractor and prove every requirement with a quote.*")
    with gr.Tab("1. Подборка / Digest"):
        with gr.Row():
            services = gr.Textbox(", ".join(DEMO["services"]), label="Услуги компании / Services", lines=3, max_length=1500)
            with gr.Column():
                inds = gr.CheckboxGroup(TITLES, value=DEMO["industries"], label="Отрасли / Industries")
                home = gr.Dropdown(scorer.REGIONS, value=DEMO["home_regions"], multiselect=True, label="Свои регионы / Home regions")
                work = gr.Dropdown(scorer.REGIONS, value=DEMO["work_regions"], multiselect=True, label="Готовы выезжать / Will travel to")
            with gr.Column():
                amin = gr.Number(DEMO["amount_min"], label="Сумма от, ₸ / Min", minimum=0)
                amax = gr.Number(DEMO["amount_max"], label="Сумма до, ₸ / Max", minimum=0)
        go = gr.Button("Подобрать лоты / Find tenders", variant="primary")
        stats = gr.Markdown()
        table = gr.Dataframe(headers=["Балл", "Вывод", "Лот", "Сумма", "Регион", "Приём до", "Почему", "Заказчик", "Ссылка"],
                             column_widths=["5%", "12%", "20%", "9%", "9%", "9%", "15%", "13%", "8%"],
                             interactive=False, wrap=True)
        go.click(run_digest, [services, inds, home, work, amin, amax], [stats, table], concurrency_id="llm", concurrency_limit=1)
    with gr.Tab("2. Разбор лота / Lot analysis"):
        lot = gr.Dropdown(choices=lot_choices(), label="Лот / Tender")
        file = gr.File(label="Техзадание, если есть: PDF, DOCX, TXT до 10 МБ / Tender document", file_types=[".pdf", ".docx", ".txt"], type="filepath")
        go2 = gr.Button("Разобрать / Analyse", variant="primary")
        result = gr.Markdown()
        go2.click(run_analysis, [lot, file], result, concurrency_id="llm", concurrency_limit=1)
    with gr.Tab("3. Проверка контрагента / Company check"):
        bin_ = gr.Textbox(label="БИН, 12 цифр / Company BIN", max_length=20)
        go3 = gr.Button("Проверить / Check", variant="primary")
        verdict = gr.Markdown()
        go3.click(run_check, bin_, verdict, concurrency_id="portal", concurrency_limit=1)
    with gr.Tab("4. Журнал агентов / Agent trace"):
        refresh = gr.Button("Обновить / Refresh")
        log_table = gr.Dataframe(headers=["Время", "Агент", "Лот", "Статус", "Модель", "мс", "Решение", "Заметка"], interactive=False, wrap=True)
        refresh.click(show_trace, None, log_table)
    gr.Markdown("Подсказка, а не юридическое заключение. Заявку подписывает и подаёт компания. Не загружайте документы с персональными данными.")

if __name__ == "__main__":
    port = os.getenv("PORT")      # на Render порт задаёт хостинг, локально сайт виден только на этом компьютере
    demo.queue(max_size=20).launch(max_file_size="10mb", server_name="0.0.0.0" if port else "127.0.0.1",
                                   server_port=int(port) if port else None)
