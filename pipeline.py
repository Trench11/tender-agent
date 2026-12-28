r"""
Оркестратор: лоты из базы -> классификатор -> оценщик -> утренняя подборка.

  .venv\Scripts\python pipeline.py --limit 20        проба
  .venv\Scripts\python pipeline.py --max-seconds 55  порциями; готовое из журнала не пересчитывается
"""
import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import requests

import details
import classifier
import db
import llm
import notify
import scorer
import trace

ROOT = Path(__file__).parent


def load(name):
    return json.loads((ROOT / "profiles" / name).read_text(encoding="utf-8"))


def run_agent(con, run_id, agent, version, lots, batch, fn, finish, stop_at, pause):
    """Пачки через LLM с журналом. Пропущенные моделью лоты повторяем один раз, потом failed."""
    done, failed, todo = {}, [], []
    for lot in lots:
        cached = trace.last_ok(con, lot["lot_number"], agent, version)
        if cached:
            done[lot["lot_number"]] = cached
        else:
            todo.append(lot)
    if done:
        print(f"  {agent}: {len(done)} готово раньше", flush=True)
    for i in range(0, len(todo), batch):
        if time.time() > stop_at:
            print(f"  {agent}: время вышло, осталось {len(todo) - i}", flush=True)
            break
        left, note = todo[i:i + batch], ""
        for _ in range(2):
            try:
                res = fn(left)
            except llm.LLMError as e:
                note = str(e)
                continue
            for lot in [l for l in left if l["lot_number"] in res.data]:
                d = finish(lot, res.data[lot["lot_number"]])
                trace.log(con, run_id, lot["lot_number"], agent, version, "ok", d, res)
                done[lot["lot_number"]] = d
            left = [l for l in left if l["lot_number"] not in res.data]
            note = "модель пропустила лот"
            print(f"  {agent}: {len(done)}/{len(lots)} ({res.model}, {res.ms} мс)", flush=True)
            if not left:
                break
        for lot in left:
            trace.log(con, run_id, lot["lot_number"], agent, version, "failed", note=note)
            failed.append(lot["lot_number"])
        con.commit()
        if left:
            print(f"  {agent}: сбой у {len(left)} лотов: {note}", flush=True)
        time.sleep(pause)
    con.commit()
    return done, failed


def refine(con, lot, cls, s, company, industries):
    """Уточняем балл по карточке лота: регион берём из места оказания услуги."""
    try:
        d = details.get(con, lot)
    except (requests.RequestException, ValueError):
        return s, None
    region = details.region(d["card"], scorer.REGIONS)
    if region and region != s["region"]:
        s = scorer.score(lot, cls, {"work_fit": s["work_fit"], "fit_reason": s["reason"], "region": region},
                         company, industries)
    return s, d["deadline"]


def digest(items, company, stats) -> str:
    out = [f"# Подборка на {datetime.now():%d.%m.%Y}", "", f"Компания: {company['name']}", stats, ""]
    for n, (lot, cls, s, deadline) in enumerate(items, 1):
        out += [f"## {n}. {s['score']}/100, {s['verdict']}: {lot['announce_name']}", "",
                f"- Заказчик: {lot['customer']}",
                f"- Сумма: {scorer.money(lot['amount']) if lot['amount'] else scorer.NOT_STATED}",
                f"- Приём заявок до: {deadline or 'не удалось получить, смотреть на портале'}",
                f"- Способ: {lot['method']}", f"- Регион: {s['region'] or scorer.NOT_STATED}",
                f"- Почему подходит: {s['reason']}",
                "- Проверить: " + "; ".join(s["missing"]), "- Риски: " + "; ".join(s["risks"]),
                f"- Лот {lot['lot_number']}: {lot['url']}", ""]
    if not items:
        out.append("Подходящих лотов нет.")
    out.append("Подсказка, а не юридическое заключение. Перед подачей проверьте техзадание. Подписывает и подаёт компания.")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-seconds", type=int, default=55)
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--min-score", type=int, default=60)
    ap.add_argument("--pause", type=float, default=4, help="секунд между вызовами LLM")
    ap.add_argument("--telegram", action="store_true", help="отправить подборку в Telegram")
    ap.add_argument("--company", default="demo_company.json")
    args = ap.parse_args()

    company = load(args.company)
    industries = {k: v for k, v in load("industries.json").items() if not k.startswith("_")}
    con = db.connect()
    trace.init(con)
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    stop_at = time.time() + args.max_seconds
    # только лоты, которые сборщик видел активными в день последнего сбора
    lots = con.execute("SELECT * FROM lots WHERE substr(last_seen,1,10)=(SELECT substr(MAX(last_seen),1,10) FROM lots) "
                       "ORDER BY first_seen DESC, lot_number").fetchall()
    lots = lots[:args.limit] if args.limit else lots
    print(f"Лотов: {len(lots)}")

    cls, f1 = run_agent(con, run_id, "classifier", classifier.VERSION, lots, classifier.BATCH,
                        lambda b: classifier.classify(b, industries), lambda lot, d: d, stop_at, args.pause)
    fit = [l for l in lots if cls.get(l["lot_number"], {}).get("industry") in company["industries"]]
    scored, f2 = run_agent(con, run_id, "scorer", f"{scorer.VERSION}:{company['id']}", fit, scorer.BATCH,
                           lambda b: scorer.judge(b, company),
                           lambda lot, d: scorer.score(lot, cls[lot["lot_number"]], d, company, industries),
                           stop_at, args.pause)

    ranked = sorted((l for l in fit if scored.get(l["lot_number"], {}).get("score", 0) >= args.min_score),
                    key=lambda l: (-scored[l["lot_number"]]["score"], -(l["amount"] or 0)))
    now, items = datetime.now().isoformat(sep=" ", timespec="seconds"), []
    for l in ranked[:args.top * 2]:
        if len(items) == args.top:
            break
        c = cls[l["lot_number"]]
        s, deadline = refine(con, l, c, scored[l["lot_number"]], company, industries)
        if deadline and deadline < now or s["score"] < args.min_score:
            continue
        items.append((l, c, s, deadline))

    relevant = sum(d["relevant"] for d in cls.values())
    stats = (f"Лотов в базе за день: {len(lots)}, классифицировано {len(cls)}, по нашим отраслям {relevant}, "
             f"по профилю {len(fit)}, оценено {len(scored)}, от {args.min_score} баллов {len(ranked)}, "
             f"сбоев {len(f1) + len(f2)}")
    items.sort(key=lambda x: -x[2]["score"])
    text = digest(items, company, stats)
    path = ROOT / "data" / f"digest_{datetime.now():%Y-%m-%d}.md"
    path.write_text(text, encoding="utf-8")
    print("\n" + text + f"\n\nСохранено: {path}")
    if args.telegram:
        print("Telegram:", "отправлено" if notify.send(text) else "нет токена, не отправлено")


if __name__ == "__main__":
    main()
