"""Демо-срез для публичного сайта: немного открытых лотов и решения агентов по ним.
Победители, поставщики, контакты и профили клиентов сюда не попадают."""
import json
import sys
from datetime import datetime
from pathlib import Path

import requests

import classifier
import db
import details
import pipeline
import scorer
import trace

PATH = Path(__file__).parent / "demo" / "snapshot.json"
PER_INDUSTRY = {"low_current": 24, "gas": 8, "water": 6, "other": 4}


def build(cards=10):
    con, company = db.connect(), pipeline.load("demo_company.json")
    trace.init(con)
    ver = f"{scorer.VERSION}:{company['id']}"
    rows = con.execute("SELECT * FROM lots WHERE substr(last_seen,1,10)=(SELECT substr(MAX(last_seen),1,10) FROM lots)")
    items = []
    for lot in rows.fetchall():
        c = trace.last_ok(con, lot["lot_number"], "classifier", classifier.VERSION)
        if c:
            items.append((dict(lot), c, trace.last_ok(con, lot["lot_number"], "scorer", ver)))
    items.sort(key=lambda x: -(x[2] or {}).get("score", 0))
    left, out = dict(PER_INDUSTRY), []
    for lot, c, s in items:
        if left.get(c["industry"], 0) > 0:
            left[c["industry"]] -= 1
            out.append({"lot": lot, "classifier": c, "scorer": s, "details": None})
    for x in out[:cards]:
        try:
            x["details"] = details.get(con, x["lot"])
        except (requests.RequestException, ValueError) as e:
            print(x["lot"]["lot_number"], type(e).__name__)
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps({"built": datetime.now().isoformat(timespec="minutes"), "company": company["id"],
                                "items": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Лотов: {len(out)}, карточек: {sum(bool(x['details']) for x in out)}")


def load(con):
    """Заполнить пустую базу срезом."""
    snap = json.loads(PATH.read_text(encoding="utf-8"))
    trace.init(con)
    con.execute(details.SCHEMA)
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
    con.commit()


if __name__ == "__main__":
    build(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
