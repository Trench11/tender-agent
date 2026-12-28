"""Демо-срез для публичного сайта: немного открытых лотов и решения агентов по ним.
Победители, поставщики, контакты и профили клиентов сюда не попадают."""
import itertools
import json
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import requests

import classifier
import counterparty
import db
import details
import pipeline
import scorer
import trace

PATH = Path(__file__).parent / "demo" / "snapshot.json"
PER_INDUSTRY = {"low_current": 16, "gas": 7, "water": 6, "hvac": 7, "electrical": 6, "other": 3}     # всего не больше app.MAX_LOTS


def open_lots(con):
    """Лоты последнего сбора, куда можно подать заявку самому, с решением классификатора. Сначала новые."""
    rows = con.execute("SELECT * FROM lots WHERE substr(last_seen,1,10)=(SELECT substr(MAX(last_seen),1,10) FROM lots) "
                       "ORDER BY CAST(announce_id AS INTEGER) DESC").fetchall()
    for lot in rows:
        c = trace.last_ok(con, lot["lot_number"], "classifier", classifier.VERSION)
        if c and "одного источника" not in (lot["method"] or "").lower():
            yield dict(lot), c


def fetch(seconds, only=()):
    """Карточки и сроки с портала. Идём по отраслям по очереди, портал просит паузу 5 секунд."""
    con, stop = db.connect(), time.time() + seconds
    trace.init(con)
    con.execute(details.SCHEMA)
    known = {r[0] for r in con.execute("SELECT lot_number FROM lot_details")}
    queues = {k: [] for k in only or PER_INDUSTRY if k != "other"}
    for lot, c in open_lots(con):
        if c["industry"] in queues and lot["lot_number"] not in known:
            queues[c["industry"]].append(lot)
    order = [lot for group in itertools.zip_longest(*queues.values()) for lot in group if lot]
    done = 0
    for lot in order:
        if time.time() > stop:
            break
        try:
            d = details.get(con, lot)
            done += 1
            print(lot["lot_number"], d["deadline"], lot["announce_name"][:60], flush=True)
        except (requests.RequestException, ValueError) as e:
            print(lot["lot_number"], type(e).__name__, flush=True)
    print(f"Карточек получено: {done}, осталось без карточки: {len(order) - done}")


def check_customers(seconds):
    """Заказчики из демо-среза: есть ли они в реестрах недобросовестных. «Не удалось» не сохраняем."""
    con, stop = db.connect(), time.time() + seconds
    done = counterparty.saved(con)
    cards = [x["details"]["card"] for x in json.loads(PATH.read_text(encoding="utf-8"))["items"] if x["details"]]
    todo = [b for b in dict.fromkeys(c.get("БИН заказчика") for c in cards) if b and b not in done]
    for n, b in enumerate(todo):
        if time.time() > stop:
            print("Осталось:", len(todo) - n)
            break
        r = counterparty.check(b)
        print(b, r["status"], flush=True)
        if r["status"] != "unknown":
            con.execute("INSERT OR REPLACE INTO customer_checks VALUES (?,?,?)", (b, r["status"], datetime.now().isoformat(timespec="minutes")))
            con.commit()


def build():
    con, company = db.connect(), pipeline.load("demo_company.json")
    trace.init(con)
    ver, now = f"{scorer.VERSION}:{company['id']}", f"{datetime.now():%Y-%m-%d %H:%M:%S}"
    cards = {r["lot_number"]: {"card": json.loads(r["card"]), "deadline": r["deadline"]} for r in con.execute("SELECT * FROM lot_details")}
    items, checks = [], counterparty.saved(con)
    for lot, c in open_lots(con):
        d, s = cards.get(lot["lot_number"]), trace.last_ok(con, lot["lot_number"], "scorer", ver)
        if c["industry"] == "other" or d and (d["deadline"] or "") > now:
            items.append({"lot": lot, "classifier": c, "scorer": s, "details": d,
                          "customer_check": checks.get((d or {"card": {}})["card"].get("БИН заказчика"))})
    # подходящие демо-компании вперёд, внутри - у кого больше времени до конца приёма
    items.sort(key=lambda x: ((x["scorer"] or {}).get("score", 0) >= 60, (x["details"] or {}).get("deadline") or ""), reverse=True)
    left, out = dict(PER_INDUSTRY), []
    for x in items:
        if left.get(x["classifier"]["industry"], 0) > 0:
            left[x["classifier"]["industry"]] -= 1
            out.append(x)
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps({"built": datetime.now().isoformat(timespec="minutes"), "company": company["id"],
                                "items": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Лотов: {len(out)}, по отраслям: {dict(Counter(x['classifier']['industry'] for x in out))}")
    print("Сроки:", dict(sorted(Counter((x["details"]["deadline"] or "")[:10] for x in out if x["details"]).items())))


def load(con):
    """Заполнить пустую базу срезом."""
    snap = json.loads(PATH.read_text(encoding="utf-8"))
    trace.init(con)
    con.execute(details.SCHEMA)
    con.execute(counterparty.SCHEMA)
    cols = [r[1] for r in con.execute("PRAGMA table_info(lots)")]
    for x in snap["items"]:
        lot, n = x["lot"], x["lot"]["lot_number"]
        con.execute(f"INSERT OR IGNORE INTO lots VALUES ({','.join('?' * len(cols))})", [lot[c] for c in cols])
        trace.log(con, "snapshot", n, "classifier", classifier.VERSION, "ok", x["classifier"], note="из демо-среза")
        if x["scorer"]:
            trace.log(con, "snapshot", n, "scorer", f"{scorer.VERSION}:{snap['company']}", "ok", x["scorer"], note="из демо-среза")
        if x["details"]:
            con.execute("INSERT OR IGNORE INTO lot_details VALUES (?,?,?,?)",
                        (n, json.dumps(x["details"]["card"], ensure_ascii=False), x["details"]["deadline"], snap["built"]))
            if x.get("customer_check"):
                con.execute("INSERT OR IGNORE INTO customer_checks VALUES (?,?,?)",
                            (x["details"]["card"]["БИН заказчика"], x["customer_check"]["status"], x["customer_check"]["at"]))
    con.commit()


if __name__ == "__main__":
    if sys.argv[1:2] == ["fetch"]:
        fetch(int(sys.argv[2]) if len(sys.argv) > 2 else 60, sys.argv[3:])
    elif sys.argv[1:2] == ["check"]:
        check_customers(int(sys.argv[2]) if len(sys.argv) > 2 else 60)
    else:
        build()
