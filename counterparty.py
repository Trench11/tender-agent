"""Отдельный модуль: проверка контрагента по БИН. Без LLM: здесь нужны факты из реестра, а не мнение.
Используем публичный поиск портала. Введённые БИН не сохраняем."""
import re

import requests

from details import OLD, clean, polite

PORTAL_DOWN = (requests.ConnectionError, requests.Timeout)
TRIES = 3       # связь с порталом бывает нестабильной


def patient(fetch, *args, **kw):
    for left in range(TRIES - 1, -1, -1):
        try:
            return fetch(*args, **kw)
        except PORTAL_DOWN:
            if not left:
                raise

REGISTRIES = {"rnu": "Реестр недобросовестных участников госзакупок",
              "rnu_quasi": "Реестр недобросовестных участников закупок (квазигоссектор)"}


def parse(page: str, bin_: str):
    """Список записей. None, если страница не похожа на результат поиска: это НЕ значит «чисто»."""
    table = re.search(r'<table id="search-result".*?</table>', page, re.S)
    if not table or bin_ not in page:       # портал повторяет БИН в поле фильтра
        return None
    found = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table[0], re.S):
        cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if bin_ in cells:
            link = re.search(r'href="([^"]+)"', row)
            found.append({"number": cells[0], "name": cells[1], "url": link[1] if link else ""})
    if not found and not re.search(r"из\s+0\s+запис", page):
        return None
    return found


def check(bin_: str, con=None, fetch=polite) -> dict:
    bin_ = re.sub(r"\D", "", bin_ or "")
    if len(bin_) != 12:
        raise ValueError("БИН состоит из 12 цифр")
    registries, down = {}, False
    for key, title in REGISTRIES.items():
        if down:        # портал недоступен: второй раз не ждём
            registries[title] = None
            continue
        try:
            registries[title] = parse(patient(fetch, "GET", f"{OLD}/ru/registry/{key}", params={"filter[biin]": bin_}), bin_)
        except requests.RequestException as e:
            registries[title], down = None, isinstance(e, PORTAL_DOWN)
    values = list(registries.values())
    status = "listed" if any(values) else "unknown" if None in values else "clear"
    wins = []
    if con is not None and con.execute("SELECT 1 FROM sqlite_master WHERE name='awards'").fetchone():
        wins = [dict(r) for r in con.execute("SELECT * FROM awards WHERE winner_bin=?", (bin_,))]
    return {"bin": bin_, "status": status, "registries": registries, "wins": wins,
            "links": {t: f"{OLD}/ru/registry/{k}?filter%5Bbiin%5D={bin_}" for k, t in REGISTRIES.items()}}
