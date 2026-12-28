"""Карточка лота с портала: место, срок, аванс, приём заявок. Обычный код, без LLM.
ФИО и почту представителя заказчика не сохраняем. Папку /upload/ не трогаем (robots.txt)."""
import html
import json
import re
import time
from datetime import datetime

import requests
import truststore

from collector import CRAWL_DELAY, HEADERS

truststore.inject_into_ssl()
OLD = "https://old.goszakup.gov.kz"
KEEP = ["Лот №", "Статус лота", "БИН заказчика", "Наименование заказчика", "Наименование ТРУ", "Краткая характеристика",
        "Дополнительная характеристика", "Количество", "Запланированная сумма", "Размер авансового платежа %",
        "Место поставки товара, КАТО", "Срок поставки ТРУ"]
SCHEMA = """CREATE TABLE IF NOT EXISTS lot_details (
    lot_number TEXT PRIMARY KEY, card TEXT, deadline TEXT, fetched_at TEXT)"""
_last = 0.0


def polite(method, url, **kw):
    """Любой запрос к порталу: не чаще раза в CRAWL_DELAY секунд."""
    global _last
    time.sleep(max(0, _last + CRAWL_DELAY - time.time()))
    try:
        r = requests.request(method, url, headers=HEADERS, timeout=(8, 20), **kw)
        r.raise_for_status()
        return r.text
    finally:
        _last = time.time()


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def parse_card(page: str) -> dict:
    """Пары «поле - значение» из строк таблицы карточки."""
    out = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cells = [clean(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]
        if len(cells) >= 2 and cells[0].rstrip(":") in KEEP and cells[1]:
            out[cells[0].rstrip(":")] = " ".join(cells[1:])
    return out


def parse_deadline(page: str):
    m = re.search(r"Срок окончания приема заявок</label>.*?value=\"([^\"]+)\"", page, re.S)
    return html.unescape(m.group(1)) if m else None


def get(con, lot, refresh=False) -> dict:
    con.execute(SCHEMA)
    row = con.execute("SELECT * FROM lot_details WHERE lot_number=?", (lot["lot_number"],)).fetchone()
    if row and not refresh:
        return {"card": json.loads(row["card"]), "deadline": row["deadline"]}
    lot_id = lot["lot_number"].split("-")[0]
    card = parse_card(polite("POST", f"{OLD}/ru/announce/ajax_load_lot/{lot['announce_id']}/", data={"id": lot_id}))
    if not card:
        raise ValueError("портал не вернул карточку лота")
    deadline = parse_deadline(polite("GET", lot["url"]))
    con.execute("INSERT OR REPLACE INTO lot_details VALUES (?,?,?,?)",
                (lot["lot_number"], json.dumps(card, ensure_ascii=False), deadline,
                 datetime.now().isoformat(timespec="seconds")))
    con.commit()
    return {"card": card, "deadline": deadline}


def as_text(card: dict) -> str:
    return "\n".join(f"{k}: {v}" for k, v in card.items())


def region(card: dict, regions: list[str]):
    """Регион из места оказания услуги: точнее, чем догадка модели по названию заказчика."""
    place = card.get("Место поставки товара, КАТО", "").lower().replace("г. ", "г.").replace("область абай", "абайская область")
    for r in regions:
        if r.startswith("г. ") and re.search(rf"\d,?\s*{re.escape(r.lower().replace('г. ', 'г.'))}", place):
            return r
    return next((r for r in regions if not r.startswith("г. ") and r.lower() in place), None)
