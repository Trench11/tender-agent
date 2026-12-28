"""Веб-сайт. Запуск: python app.py. Внутри те же агенты, что и в pipeline.py; интерфейс в папке static."""
import hashlib
import hmac
import json
import os
import queue
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
import uvicorn
from fastapi import BackgroundTasks, FastAPI, File, Form, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import bot
import classifier
import counterparty
import critic
import db
import details
import documents
import extractor
import live
import llm
import pipeline
import registry
import scorer
import snapshot
import store
import trace

HOSTED = bool(os.getenv("PORT"))                     # на хостинге порт задаёт сам хостинг
DAILY_RUNS = int(os.getenv("DAILY_RUNS", "150"))     # защита бесплатных лимитов на публичном сайте
MAX_LOTS = 45
STATIC = Path(__file__).parent / "static"
INDUSTRIES = {k: v for k, v in pipeline.load("industries.json").items() if not k.startswith("_")}
DEMO = pipeline.load("demo_company.json")
VERDICT = {"смотреть первым": "first", "проверить": "check", "слабое совпадение": "weak", "не подавать": "skip"}
_count, _used = threading.Lock(), {"day": "", "n": 0}
_llm, _portal = threading.Semaphore(1), threading.Semaphore(1)
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class Fail(Exception):
    """Понятная пользователю ошибка: текст по коду показывает интерфейс на нужном языке."""
    def __init__(self, code, status=400):
        self.code, self.status = code, status


@app.exception_handler(Fail)
def on_fail(_, e):
    return JSONResponse({"error": e.code}, e.status)


@app.middleware("http")
async def guard(request: Request, call_next):
    if int(request.headers.get("content-length") or 0) > documents.MAX_BYTES + 100_000:
        return JSONResponse({"error": "file_big"}, 413)
    r = await call_next(request)
    r.headers["Content-Security-Policy"] = ("default-src 'self'; style-src 'self' https://fonts.googleapis.com; "
                                            "font-src https://fonts.gstatic.com; frame-ancestors 'none'")
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["Cache-Control"] = "no-cache"
    return r


def spend():
    """Один запуск моделей. Готовые решения из журнала лимит не тратят."""
    with _count:
        today = f"{datetime.now():%Y-%m-%d}"
        if _used["day"] != today:
            _used.update(day=today, n=0)
        if _used["n"] >= DAILY_RUNS:
            raise Fail("limit", 429)
        _used["n"] += 1


class turn:
    """Очередь к моделям или порталу: по одному, ждём недолго."""
    def __init__(self, gate):
        self.gate = gate

    def __enter__(self):
        if not self.gate.acquire(timeout=40):
            raise Fail("busy", 503)

    def __exit__(self, *_):
        self.gate.release()


def connect():
    con = db.connect()
    trace.init(con)
    con.execute(details.SCHEMA)
    if snapshot.PATH.exists() and not con.execute("SELECT 1 FROM lots LIMIT 1").fetchone():
        snapshot.load(con)
    return con


def saved_cards(con):
    return {r["lot_number"] for r in con.execute("SELECT lot_number FROM lot_details")}


def lots_today(con):
    """Лоты последнего сбора: сначала те, по которым уже есть карточка с портала."""
    rows = con.execute("SELECT * FROM lots WHERE substr(last_seen,1,10)=(SELECT substr(MAX(last_seen),1,10) FROM lots) "
                       "ORDER BY first_seen DESC, lot_number").fetchall()
    known = saved_cards(con)
    return sorted(rows, key=lambda r: r["lot_number"] not in known)[:MAX_LOTS]


class Profile(BaseModel):
    services: str = Field(max_length=1500)
    industries: list[str] = Field(max_length=10)
    home: list[str] = Field(default=[], max_length=30)
    travel: list[str] = Field(default=[], max_length=30)
    amount_min: float = Field(default=0, ge=0, le=1e13)
    amount_max: float = Field(gt=0, le=1e13)


def make_company(p: Profile) -> dict:
    services = [s.strip()[:100] for s in p.services.replace("\n", ",").split(",") if s.strip()][:15]
    industries = [i for i in INDUSTRIES if i in p.industries]
    home = [r for r in scorer.REGIONS if r in p.home]
    work = [r for r in scorer.REGIONS if r in p.home or r in p.travel]
    if not services or not industries:
        raise Fail("profile")
    if p.amount_min > p.amount_max:
        raise Fail("amounts")
    c = {"industries": industries, "services": services, "home_regions": home, "work_regions": work,
         "amount_min": p.amount_min, "amount_max": p.amount_max}
    if all(sorted(c[k]) == sorted(DEMO[k]) if isinstance(c[k], list) else c[k] == DEMO[k] for k in c):
        return DEMO
    c["id"] = "web-" + hashlib.sha256(repr(sorted(c.items())).encode()).hexdigest()[:12]
    return {**c, "name": "Профиль с сайта", "permits": []}


@app.get("/api/state")
def state():
    con = connect()
    try:
        lots = lots_today(con)
        cards = saved_cards(con)
        usable = [l for l in lots if not HOSTED or l["lot_number"] in cards]
        return {"industries": [{"id": k, "title": v["title"]} for k, v in INDUSTRIES.items()], "regions": scorer.REGIONS,
                "demo": {"services": ", ".join(DEMO["services"]), "industries": DEMO["industries"], "home": DEMO["home_regions"],
                         "amount_min": DEMO["amount_min"], "amount_max": DEMO["amount_max"]},
                "lots": [{"id": l["lot_number"], "name": l["announce_name"], "amount": l["amount"]} for l in usable]}
    finally:
        con.close()


@app.post("/api/digest")
def digest(profile: Profile):
    company = make_company(profile)
    with turn(_llm):
        con = connect()
        try:
            run_id, stop = datetime.now().strftime("web-%H%M%S"), time.time() + 80
            lots = lots_today(con)

            def paid(fn):
                def call(batch):
                    spend()
                    return fn(batch)
                return call
            cls, _ = pipeline.run_agent(con, run_id, "classifier", classifier.VERSION, lots, classifier.BATCH,
                                        paid(lambda b: classifier.classify(b, INDUSTRIES)), lambda l, d: d, stop, 1)
            fit = [l for l in lots if cls.get(l["lot_number"], {}).get("industry") in company["industries"]]
            done, _ = pipeline.run_agent(con, run_id, "scorer", f"{scorer.VERSION}:{company['id']}", fit, scorer.BATCH,
                                         paid(lambda b: scorer.judge(b, company)),
                                         lambda l, d: scorer.score(l, cls[l["lot_number"]], d, company, INDUSTRIES), stop, 1)
            cards, items = saved_cards(con), []
            for l in fit:
                s, deadline = done.get(l["lot_number"]), None
                if not s:
                    continue
                if l["lot_number"] in cards:
                    s, deadline = pipeline.refine(con, l, cls[l["lot_number"]], s, company, INDUSTRIES)
                items.append({"id": l["lot_number"], "name": l["announce_name"], "customer": l["customer"], "amount": l["amount"],
                              "method": l["method"], "url": l["url"], "deadline": deadline, "score": s["score"],
                              "verdict": VERDICT[s["verdict"]], "region": s["region"], "reason": s["reason"],
                              "work_fit": s["work_fit"], "blockers": s["blockers"], "security": s["security"], "missing": s["missing"], "risks": s["risks"],
                              "can_analyse": not HOSTED or l["lot_number"] in cards, **customer(con, l["lot_number"])})
            items.sort(key=lambda x: -x["score"])
            return {"collected": max((l["last_seen"] for l in lots), default="")[:10], "seen": len(lots), "fit": len(fit),
                    "left": len(lots) - len(cls) + len(fit) - len(done), "items": items}
        finally:
            con.close()


@app.post("/api/analyse")
def analyse(lot: str = Form(""), file: UploadFile | None = File(None)):
    if not lot and not file:
        raise Fail("nothing")
    parts, info, portal_failed = [], None, False
    if file:
        data = file.file.read(documents.MAX_BYTES + 1)
        if len(data) > documents.MAX_BYTES:
            raise Fail("file_big", 413)
        try:
            parts.append(documents.read(file.filename or "", data))
        except ValueError:
            raise Fail("file_bad")
    with turn(_llm):
        con = connect()
        try:
            if lot:
                row = con.execute("SELECT * FROM lots WHERE lot_number=?", (lot,)).fetchone()
                if not row:
                    raise Fail("no_lot", 404)
                info = {"name": row["announce_name"], "url": row["url"], "deadline": None}
                try:
                    d = details.get(con, row)
                    parts.insert(0, details.as_text(d["card"]))
                    info["deadline"] = d["deadline"]
                    info.update(customer=row["customer"], **customer(con, lot))
                except (requests.RequestException, ValueError):
                    if not file:
                        raise Fail("portal", 502)
                    portal_failed = True
            spend()
            run_id = datetime.now().strftime("web-%H%M%S")

            def log(agent, status, decision, res, note):
                if agent == "quotes":       # промежуточный шаг для экрана агентов
                    return
                # содержимое загруженных файлов в журнал не пишем, только факт работы
                brief = {"items": len(decision.get("facts", decision))} if decision else None
                version = extractor.VERSION if agent == "extractor" else critic.VERSION
                trace.log(con, run_id, lot or "файл", agent, version, status, brief, res, note)
                con.commit()
            try:
                r = critic.analyse("\n\n".join(parts), log)
            except llm.LLMError:
                raise Fail("models", 503)
            found = {f["kind"] for f in r["facts"]}
            return {**r, "lot": info, "portal_failed": portal_failed,
                    "absent": [k for k in ("licence", "experience", "staff", "penalty", "security") if k not in found]}
        finally:
            con.close()


class Name(BaseModel):
    name: str = Field(min_length=3, max_length=120)


@app.post("/api/company")
def company_by_name(body: Name):
    if HOSTED:      # портал не отвечает серверу сайта: ищем в копии реестра и среди заказчиков наших лотов
        con = connect()
        try:
            cards = [json.loads(r["card"]) for r in con.execute("SELECT card FROM lot_details")]
        finally:
            con.close()
        known = [(c["БИН заказчика"], c.get("Наименование заказчика", "")) for c in cards if c.get("БИН заказчика")]
        return {"found": registry.by_name(body.name, known), "copy": registry.copy().get("at")}
    with turn(_portal):
        try:
            return {"found": counterparty.find(body.name.strip()), "copy": None}
        except (requests.RequestException, ValueError):
            raise Fail("find", 502)


def customer(con, lot_number) -> dict:
    """БИН заказчика из карточки лота и готовая проверка. Вводить БИН руками не нужно."""
    row = con.execute("SELECT card FROM lot_details WHERE lot_number=?", (lot_number,)).fetchone()
    b = json.loads(row["card"]).get("БИН заказчика", "") if row else ""
    return {"customer_bin": b, "customer_check": registry.status(b)}


class Bin(BaseModel):
    bin: str = Field(max_length=20)


@app.post("/api/check")
def check(body: Bin):
    with turn(_portal):
        con = connect()
        try:
            r = counterparty.check(body.bin, con, use_copy=HOSTED)
        except ValueError:
            raise Fail("bin")
        finally:
            con.close()
    return {"status": r["status"], "at": datetime.now(timezone.utc).isoformat(), "copy": registry.copy().get("at") if HOSTED else None,
            "registries": [{"title": t, "found": f, "link": r["links"][t]} for t, f in r["registries"].items()],
            "wins": {"n": len(r["wins"]), "total": sum(w["amount"] or 0 for w in r["wins"])}}


@app.get("/api/trace")
def show_trace():
    con = connect()
    try:
        return [{"agent": r["agent"], "lot": r["lot_number"], "ok": r["status"] == "ok", "model": r["model"] or "", "ms": r["ms"]}
                for r in con.execute("SELECT * FROM trace ORDER BY id DESC LIMIT 60")]
    finally:
        con.close()


@app.api_route("/healthz", methods=["GET", "HEAD"])
def health():
    """Для внешнего пинга, чтобы бесплатный сервер не засыпал. Базу и модели не трогает."""
    return {"ok": True}


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/hackathon")
def hackathon():
    return FileResponse(STATIC / "hackathon.html")


class Live(BaseModel):
    lot: str = Field(max_length=60)
    plant: bool = False         # подбросить два ложных условия
    outage: bool = False        # отключить первую модель классификатора


@app.post("/api/live")
def live_run(body: Live):
    """Агенты работают заново, без сохранённых решений. Каждый шаг уходит на страницу сразу, строкой JSON."""
    con = connect()
    try:
        row = con.execute("SELECT * FROM lots WHERE lot_number=?", (body.lot,)).fetchone()
        card = con.execute("SELECT card FROM lot_details WHERE lot_number=?", (body.lot,)).fetchone()
    finally:
        con.close()
    if not row or not card:
        raise Fail("no_lot", 404)
    q = queue.Queue()

    def work():
        try:
            with turn(_llm):
                live.run(row, json.loads(card["card"]), INDUSTRIES, DEMO, q.put, body.plant, body.outage, spend)
        except Fail as e:
            q.put({"step": "error", "error": e.code})
        except llm.LLMError:
            q.put({"step": "error", "error": "models"})
        except Exception as e:
            print("live:", type(e).__name__, flush=True)
            q.put({"step": "error", "error": "net"})
        finally:
            q.put(None)
    threading.Thread(target=work, daemon=True).start()
    return StreamingResponse((json.dumps(e, ensure_ascii=False) + "\n" for e in iter(q.get, None)), media_type="application/x-ndjson")


def bot_digest(answers):
    """Ответы из бота превращаем в тот же профиль, что и на сайте. None - вымышленный пример."""
    if answers is None:
        return digest(Profile(services=", ".join(DEMO["services"]), industries=DEMO["industries"], home=DEMO["home_regions"],
                              amount_min=DEMO["amount_min"], amount_max=DEMO["amount_max"]))
    return digest(Profile(services=answers["services"], industries=[answers["industry"]], home=answers["regions"], amount_max=1e13))


def remember(chat, lot, status="watch"):
    """Лот в «Мои лоты». Новый копируем из набора, у сохранённого меняем статус, пустой статус убирает."""
    if store.set_status(chat, lot, status) or not status:
        return
    con = connect()
    try:
        r = con.execute("SELECT * FROM lots WHERE lot_number=?", (lot,)).fetchone()
        if not r:
            raise Fail("no_lot", 404)
        d = con.execute("SELECT deadline FROM lot_details WHERE lot_number=?", (lot,)).fetchone()
    finally:
        con.close()
    store.save_lot(chat, lot, status, {"name": r["announce_name"], "customer": r["customer"], "amount": r["amount"],
                                       "url": r["url"], "deadline": d["deadline"] if d else None})


telegram = bot.Bot(INDUSTRIES, bot_digest, lambda lot: analyse(lot, None), store=store, remember=remember)


def user(request: Request):
    chat = store.who(request.cookies.get("session"))
    if not chat:
        raise Fail("signin", 401)
    return chat


def cookie(r, name, value, age):
    r.set_cookie(name, value, max_age=age, httponly=True, secure=HOSTED, samesite="lax")


@app.post("/api/login")
def login():
    """Вход без пароля: код подтверждают в нашем Telegram-боте."""
    if not bot.token():
        raise Fail("login_off", 503)
    try:
        code, browser, number = store.login_start()
    except RuntimeError:
        raise Fail("busy", 429)
    r = JSONResponse({"link": f"https://t.me/{bot.NAME}?start=in_{code}", "number": number})
    cookie(r, "login", browser, store.LOGIN_SECONDS)
    return r


@app.post("/api/login/check")
def login_check(request: Request):
    token = store.login_finish(request.cookies.get("login"))
    r = JSONResponse({"ok": bool(token)})
    if token:
        cookie(r, "session", token, store.SESSION_SECONDS)
        r.delete_cookie("login")
    return r


@app.post("/api/logout")
def logout(request: Request):
    store.logout(request.cookies.get("session"))
    r = JSONResponse({"ok": True})
    r.delete_cookie("session")
    return r


@app.get("/api/me")
def me(request: Request):
    chat = store.who(request.cookies.get("session"))
    return {"signed": bool(chat), "profile": store.profile(chat) if chat else None, "lots": store.lots(chat) if chat else []}


class MyLot(BaseModel):
    lot: str = Field(max_length=60)
    status: str = Field(pattern="^(watch|apply|won|lost|declined|)$")


@app.post("/api/my")
def my_lot(body: MyLot, request: Request):
    chat = user(request)
    remember(chat, body.lot, body.status)
    return {"lots": store.lots(chat)}


@app.post("/api/profile")
def my_profile(p: Profile, request: Request):
    chat = user(request)
    make_company(p)         # та же проверка полей, что и перед подбором
    store.save_profile(chat, p.model_dump(include={"services", "industries", "home", "amount_min", "amount_max"}))
    return {"ok": True}


@app.post("/telegram")
def telegram_update(update: dict, request: Request, tasks: BackgroundTasks):
    sent = request.headers.get("x-telegram-bot-api-secret-token", "")
    if not bot.token() or not hmac.compare_digest(sent.encode(), bot.secret().encode()):
        raise Fail("forbidden", 403)
    tasks.add_task(telegram.handle, update)     # отвечаем сразу, чтобы Telegram не повторял запрос
    return {"ok": True}


def start_bot():
    try:
        bot.setup(os.environ["RENDER_EXTERNAL_URL"])
        print("Telegram: бот подключён", flush=True)
    except RuntimeError as e:
        print(e, flush=True)


app.mount("/static", StaticFiles(directory=STATIC), name="static")

if __name__ == "__main__":
    if bot.token() and os.getenv("RENDER_EXTERNAL_URL"):
        threading.Thread(target=start_bot, daemon=True).start()
    uvicorn.run(app, host="0.0.0.0" if HOSTED else "127.0.0.1", port=int(os.getenv("PORT") or 7860), log_level="warning")
