"""Отдельный модуль: проверка контрагента по БИН. Без LLM: здесь нужны факты из реестра, а не мнение.
Используем публичный поиск портала. Введённые БИН не сохраняем."""
import re

import requests

import registry
from details import OLD, clean, polite

PORTAL_DOWN = (requests.ConnectionError, requests.Timeout)
REGISTRIES = {"rnu": "Реестр недобросовестных участников госзакупок",
              "rnu_quasi": "Реестр недобросовестных участников закупок (квазигоссектор)"}


def find(name: str, fetch=polite) -> list:
    """Компании по названию из реестра участников портала. Строки без БИН (физлица и ИП с ИИН) пропускаем."""
    page = fetch("GET", f"{OLD}/ru/registry/supplierreg", params={"filter[name]": name})
    table = re.search(r'<table[^>]*id="search-result".*?</table>', page, re.S)
    if not table:
        raise ValueError("страница портала не похожа на результат поиска")
    out = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table[0], re.S):
        cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) >= 4 and re.fullmatch(r"\d{12}", cells[2]) and not cells[3]:
            out.setdefault(cells[2], cells[1])
    # короткие названия вперёд: обычно это сама компания, а длинные - её филиалы
    return [{"bin": b, "name": n} for b, n in sorted(out.items(), key=lambda x: len(x[1]))][:8]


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


def check(bin_: str, con=None, fetch=polite, use_copy=False) -> dict:
    bin_ = re.sub(r"\D", "", bin_ or "")
    if len(bin_) != 12:
        raise ValueError("БИН состоит из 12 цифр")
    registries, down = {}, False
    for key, title in REGISTRIES.items():
        if use_copy and registry.copy():
            if not registry.is_company(bin_):       # ИП и людей в копии нет, «не найден» было бы неправдой
                registries[title] = None
                continue
            name = registry.copy()[key].get(bin_)
            registries[title] = [{"number": "", "name": name, "url": ""}] if name else []
            continue
        if down:        # портал недоступен: второй раз не ждём
            registries[title] = None
            continue
        try:
            registries[title] = parse(fetch("GET", f"{OLD}/ru/registry/{key}", params={"filter[biin]": bin_}), bin_)
        except requests.RequestException as e:
            registries[title], down = None, isinstance(e, PORTAL_DOWN)
    values = list(registries.values())
    status = "listed" if any(values) else "unknown" if None in values else "clear"
    wins = []
    if con is not None and con.execute("SELECT 1 FROM sqlite_master WHERE name='awards'").fetchone():
        wins = [dict(r) for r in con.execute("SELECT * FROM awards WHERE winner_bin=?", (bin_,))]
    return {"bin": bin_, "status": status, "registries": registries, "wins": wins,
            "links": {t: f"{OLD}/ru/registry/{k}?filter%5Bbiin%5D={bin_}" for k, t in REGISTRIES.items()}}
