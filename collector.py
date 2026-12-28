r"""
Сборщик лотов с публичного поиска goszakup.gov.kz. LLM здесь не нужна: это обычный парсер.

Примеры:
  .venv\Scripts\python collector.py водопровод канализация газопровод --active --pages 2
  .venv\Scripts\python collector.py видеонаблюдение --pages 1

Вежливость: сайт просит паузу 5 секунд между запросами (robots.txt, Crawl-delay: 5).
"""
import argparse
import html
import re
import time

import requests
import truststore

import db

truststore.inject_into_ssl()   # берём сертификаты из Windows: у портала неполная цепочка SSL

BASE = "https://goszakup.gov.kz"
SEARCH = BASE + "/ru/search/lots"
CRAWL_DELAY = 5
HEADERS = {"User-Agent": "Mozilla/5.0 (tender-agent research prototype)"}

ACTIVE_FOR_BIDDING = "5"   # фильтр портала «Активные для участия»
TRADE_WORK = "r"           # тип предмета: работа


def _clean(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def _amount(text: str) -> float | None:
    try:
        return float(text.replace(" ", "").replace("\xa0", ""))
    except ValueError:
        return None


def parse_page(page_html: str, query: str) -> list[dict]:
    table = re.search(r'<table[^>]*id="search-result"[^>]*>(.*?)</table>', page_html, re.S)
    if not table:
        return []
    lots = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table.group(1), re.S)[1:]:
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        if len(cells) < 6:
            continue
        # ячейка 0: «<номер лота> <номер объявления> <название> Заказчик: <заказчик>»
        first = _clean(cells[0])
        m = re.match(r"(\S+)\s+(\S+)\s+(.*?)\s*Заказчик:\s*(.*)", first)
        if not m:
            continue
        lot_number, _, announce_name, customer = m.groups()
        announce = re.search(r'/ru/announce/index/(\d+)', cells[0])
        name_desc = _clean(cells[1]).removesuffix(" История").strip()
        lots.append({
            "lot_number": lot_number,
            "announce_id": announce.group(1) if announce else None,
            "announce_name": announce_name,
            "customer": customer,
            "lot_name": name_desc,
            "lot_desc": name_desc,
            "qty": _amount(_clean(cells[2])),
            "amount": _amount(_clean(cells[3])),
            "method": _clean(cells[4]),
            "status": _clean(cells[5]),
            "url": f"{BASE}/ru/announce/index/{announce.group(1)}" if announce else None,
            "query": query,
        })
    return lots


def search(query: str, pages: int = 1, active: bool = False, works_only: bool = False) -> list[dict]:
    found = []
    for page in range(1, pages + 1):
        params = {"filter[name]": query, "count_record": 50, "page": page, "search": ""}
        if active:
            params["filter[more]"] = ACTIVE_FOR_BIDDING
        if works_only:
            params["filter[trade_type]"] = TRADE_WORK
        resp = requests.get(SEARCH, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        lots = parse_page(resp.text, query)
        print(f"  {query!r} стр.{page}: {len(lots)} лотов", flush=True)
        found += lots
        if len(lots) < 50:          # последняя страница
            break
        time.sleep(CRAWL_DELAY)
    return found


def main():
    ap = argparse.ArgumentParser(description="Сбор лотов goszakup.gov.kz в SQLite")
    ap.add_argument("queries", nargs="+", help="ключевые слова в названии лота")
    ap.add_argument("--pages", type=int, default=1, help="страниц по 50 лотов на запрос")
    ap.add_argument("--active", action="store_true", help="только «приём заявок»")
    ap.add_argument("--works", action="store_true", help="только работы (не товары и услуги)")
    args = ap.parse_args()

    con = db.connect()
    for i, q in enumerate(args.queries):
        if i:
            time.sleep(CRAWL_DELAY)
        lots = search(q, args.pages, args.active, args.works)
        new = db.upsert_lots(con, lots)
        print(f"  -> сохранено {len(lots)}, новых {new}")
    total = con.execute("SELECT COUNT(*) FROM lots").fetchone()[0]
    print(f"\nВсего в базе: {total} лотов ({db.DB_PATH})")


if __name__ == "__main__":
    main()
