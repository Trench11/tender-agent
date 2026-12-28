"""Копия реестров недобросовестных участников: портал не отвечает серверу сайта, поэтому скачиваем заранее.

  .venv\\Scripts\\python registry.py        около 4 минут, пауза портала 5 секунд соблюдается

Берём записи за последние 24 месяца и только организации. Людей с ИИН не сохраняем."""
import json
import re
from datetime import date, timedelta
from pathlib import Path

from details import OLD, clean, polite

PATH = Path(__file__).parent / "demo" / "registry.json"
PAGE = 500          # наибольший размер страницы, который предлагает сам портал
MONTHS = 24
_copy = None


def is_company(x: str) -> bool:
    """В БИН пятая цифра 4, 5 или 6, в ИИН на этом месте день рождения (0-3)."""
    return bool(re.fullmatch(r"\d{4}[4-6]\d{7}", x))


def rows(page: str):
    table = re.search(r'<table id="search-result".*?</table>', page, re.S)
    total = re.search(r"из\s+(\d+)\s+запис", clean(page))
    if not table or not total:
        raise ValueError("страница портала не похожа на реестр")
    cells = [[clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>", table[0], re.S)]
    return int(total[1]), [c for c in cells if len(c) >= 3 and re.fullmatch(r"\d{12}", c[2])]


def fetch(key, **filters):
    out, page = [], 1
    while True:
        total, got = rows(polite("GET", f"{OLD}/ru/registry/{key}", params={
            "count_record": PAGE, "page": page, **{f"filter[{k}]": v for k, v in filters.items()}}))
        out += got
        if page * PAGE >= total or not got:
            if len(out) < total * 0.98:
                raise ValueError(f"получено {len(out)} из {total}")
            return out
        page += 1


def download():
    data = {"at": date.today().isoformat(), "rnu": {}, "rnu_quasi": {}}
    end = date.today()
    for _ in range(MONTHS):
        start = end - timedelta(days=30)
        got = fetch("rnu", start_date_from=start.isoformat(), start_date_to=end.isoformat())
        data["rnu"].update({c[2]: c[1] for c in got if is_company(c[2])})
        print(start, end, len(got), "организаций всего", len(data["rnu"]), flush=True)
        end = start
    data["rnu_quasi"] = {c[2]: c[1] for c in fetch("rnu_quasi") if is_company(c[2])}
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    print("Готово:", len(data["rnu"]), len(data["rnu_quasi"]))


def copy() -> dict:
    global _copy
    if _copy is None:
        _copy = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else {}
    return _copy


def status(bin_: str):
    """{"status", "at"} или None, если копии нет или БИН неизвестен."""
    c = copy()
    if not c or not bin_:
        return None
    return {"status": "listed" if bin_ in c["rnu"] or bin_ in c["rnu_quasi"] else "clear", "at": c["at"]}


def words(s: str) -> list:
    return re.findall(r"\w+", s.lower().replace("ё", "е"))


def by_name(name: str, extra=()) -> list:
    """Все слова запроса есть в названии. extra - уже известные компании: заказчики наших лотов."""
    want, c = [w for w in words(name) if w not in ("тоо", "ао", "too", "гу", "кгп")], copy()
    pool = {**dict(extra), **c.get("rnu_quasi", {}), **c.get("rnu", {})}
    hit = [(b, n) for b, n in pool.items() if want and all(any(x.startswith(w) for x in words(n)) for w in want)]
    return [{"bin": b, "name": n} for b, n in sorted(hit, key=lambda x: len(x[1]))][:8]


if __name__ == "__main__":
    download()
