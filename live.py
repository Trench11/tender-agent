"""Живой прогон четырёх агентов по одному лоту для экрана «How the agents work» (страница /hackathon).
Решения не берём из журнала. Объяснения просим на английском, цитаты остаются на языке документа."""
import classifier
import critic
import details
import extractor
import llm
import scorer

ENGLISH = {"classifier": "Write subcategory in English.",
           "scorer": "Write fit_reason in English. Keep region and region_quote exactly as specified above.",
           "extractor": "Write summary and text in English. Copy quote from the document unchanged, in its original language.",
           "critic": "The text is in English and the quote is in Russian or Kazakh: compare the meaning. Write problem in English."}


def planted(facts, source):
    """Два ложных условия. Первое ловит код (цитаты нет), второе - критик (цитата настоящая, вывод выдуман)."""
    real = next((f["quote"] for f in facts if extractor.quoted(f["quote"], source)), "")
    fakes = [{"kind": "licence", "text": "The contractor must hold a first-category construction licence.",
              "quote": "лицензия первой категории на строительно-монтажные работы"}]
    if real:
        fakes.append({"kind": "penalty", "text": "The contractor pays a penalty of 5% for each day of delay.", "quote": real})
    return fakes


def run(lot, card, industries, company, emit, plant=False, outage=False, spend=lambda: None):
    text = details.as_text(card)
    source, fakes, facts, caught = extractor.norm(text), [], {}, set()     # caught: что проверки действительно отклонили
    bad_now = []                                                           # что отклонено в текущей попытке

    def decide(action, **data):         # решение оркестратора, обычный код без модели
        emit({"step": "orchestrator", "state": "done", "action": action, **data})

    def ask(role, system, user, validate):
        spend()
        if role == "extractor" and bad_now:
            decide("retry", count=len(bad_now))
        emit({"step": role, "state": "working"})
        res = llm.ask_json(role, system + "\n" + ENGLISH[role], user, validate, skip=1 if outage and role == "classifier" else 0)
        if role == "extractor" and plant and not fakes:     # подбрасываем один раз, на исправлении агент уже отвечает сам
            fakes.extend(planted(res.data["facts"], source))
            res.data["facts"] += fakes
        return res

    def done(step, res, **data):
        emit({"step": step, "state": "done", "model": f"{res.provider}/{res.model}", "ms": res.ms, "errors": res.errors, **data})

    n = lot["lot_number"]
    emit({"step": "start", "id": n, "title": lot["announce_name"], "amount": lot["amount"], "url": lot["url"], "chars": len(text),
          "plant": plant, "outage": outage})
    r = classifier.classify([lot], industries, ask)
    cls = r.data[n]
    done("classifier", r, industry=cls["industry"], about=cls["subcategory"], confidence=cls["confidence"])
    r = scorer.judge([lot], company, ask)
    sem = r.data[n]
    sem["region"] = details.region(card, scorer.REGIONS) or sem["region"]
    s = scorer.score(lot, cls, sem, company, industries)
    done("scorer", r, work_fit=sem["work_fit"], reason=sem["fit_reason"], score=s["score"], parts=s["parts"], blocked=bool(s["blockers"]))

    is_fake = lambda f: any(f["text"] == x["text"] for x in fakes)

    def log(agent, status, decision, res, note):
        attempt = int(note[-1]) if note.startswith("попытка") else 0
        if status != "ok":
            emit({"step": agent, "state": "failed", "attempt": attempt})
        elif agent == "extractor":
            done("extractor", res, attempt=attempt, count=len(decision["facts"]), planted=len(fakes) if attempt == 1 else 0)
        elif agent == "quotes":
            facts[attempt] = decision["good"]
            bad_now[:] = decision["bad"]
            caught.update(f["text"] for f in decision["bad"] if is_fake(f))
            emit({"step": "quotes", "state": "done", "attempt": attempt, "passed": len(decision["good"]),
                  "rejected": [{"text": f["text"], "quote": f["quote"], "planted": is_fake(f)} for f in decision["bad"]]})
        elif agent == "critic":
            bad = [{**facts[attempt][int(i)], "problem": p} for i, p in decision.items() if p != "ok"]
            bad_now.extend(bad)
            caught.update(f["text"] for f in bad if is_fake(f))
            done("critic", res, attempt=attempt, passed=len(decision) - len(bad),
                 rejected=[{"text": f["text"], "quote": f["quote"], "problem": f["problem"], "planted": is_fake(f)} for f in bad])
    out = critic.analyse(text, log, ask)
    if out["manual"]:
        decide("manual", count=len(out["manual"]))
    else:
        decide("accept", count=len(out["facts"]), critic_ran=out["critic_ran"])
    emit({"step": "result", "summary": out["summary"], "facts": out["facts"], "manual": [f["text"] for f in out["manual"]],
          "critic_ran": out["critic_ran"], "attempts": out["attempts"],
          "caught": len(caught) if fakes else None, "planted": len(fakes)})
