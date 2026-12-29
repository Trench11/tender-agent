"""Экран агентов: порядок шагов, подброшенные условия и замена модели. Модели подменены."""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
import app  # noqa: E402
import live  # noqa: E402
import llm  # noqa: E402

LOT = {"lot_number": "1", "announce_name": "Обслуживание сигнализации", "lot_name": "Услуги", "customer": "ГУ", "amount": 1e6, "url": "u"}


class LiveTests(unittest.TestCase):
    def go(self, trust_all=False, **kw):
        def ask(role, system, user, validate, skip=0):
            facts = [{"kind": "term", "text": "Work lasts through 2027", "quote": "в течение 2027 года"}]
            if role == "critic":
                got = json.loads(user)["facts"]
                data = {"checks": [{"i": f["i"], "ok": trust_all or "penalty" not in f["text"], "problem": "no penalty in the quote"} for f in got]}
            else:
                data = {"classifier": {"lots": [{"id": "1", "industry": "low_current", "subcategory": "alarms", "confidence": 1}]},
                        "scorer": {"lots": [{"id": "1", "work_fit": 9, "fit_reason": "same work", "region": None}]},
                        "extractor": {"summary": "s", "facts": facts}}[role]
            return llm.Result(validate(data), "p", "m", 1, [])
        events = []
        with patch("live.llm.ask_json", ask):
            live.run(LOT, {"Срок поставки ТРУ": "в течение 2027 года"}, app.INDUSTRIES, app.DEMO, events.append, **kw)
        return events

    def test_order_and_clean_run(self):
        done = [e["step"] for e in self.go() if e.get("state") != "working"]
        self.assertEqual(done, ["start", "classifier", "scorer", "extractor", "quotes", "critic", "orchestrator", "result"])

    def test_both_planted_claims_are_caught(self):
        ev = self.go(plant=True)
        self.assertTrue(next(e for e in ev if e["step"] == "quotes")["rejected"][0]["planted"])
        self.assertTrue(next(e for e in ev if e["step"] == "critic" and e["state"] == "done")["rejected"][0]["planted"])
        self.assertEqual((ev[-1]["planted"], ev[-1]["caught"], len(ev[-1]["facts"])), (2, 2, 1))

    def test_orchestrator_decisions_follow_the_checks(self):
        kinds = lambda ev: [(e["action"], e["count"]) for e in ev if e["step"] == "orchestrator"]
        self.assertEqual(kinds(self.go()), [("accept", 1)])                       # спорить не о чем: повтора нет
        self.assertEqual(kinds(self.go(plant=True)), [("retry", 2), ("accept", 1)])

    def test_missed_claim_is_reported_honestly(self):
        self.assertEqual(self.go(plant=True, trust_all=True)[-1]["caught"], 1)

    def test_outage_uses_next_model(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "x", "GEMINI_API_KEY": "x"}), patch.dict(llm._down, clear=True):
            r = llm.ask_json("classifier", "s", "u", lambda d: d, call=lambda *a: "{}", skip=1)
            first = llm.candidates("classifier")[0]
        self.assertNotEqual((r.provider, r.model), first)
        self.assertIn("switched off", r.errors[0])


    def test_endpoint_streams_steps_and_errors(self):
        from fastapi.testclient import TestClient
        with TestClient(app.app) as c:
            self.assertEqual(c.post("/api/live", json={"lot": "нет такого"}).status_code, 404)
            lot = c.get("/api/state").json()["lots"][0]["id"]
            with patch("app.live.run", lambda *a: a[4]({"step": "start"})):
                self.assertEqual([json.loads(x) for x in c.post("/api/live", json={"lot": lot}).text.splitlines()], [{"step": "start"}])
            with patch("app.live.run", side_effect=llm.LLMError("x")):
                self.assertEqual(json.loads(c.post("/api/live", json={"lot": lot}).text)["error"], "models")


if __name__ == "__main__":
    unittest.main()
