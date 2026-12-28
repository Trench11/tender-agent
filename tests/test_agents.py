"""Офлайн-тесты: python -m unittest discover tests"""
import json
import os
import sqlite3
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
import classifier, counterparty, critic, details, documents, extractor, llm, pipeline, scorer, trace  # noqa: E402
import requests  # noqa: E402
from openai import OpenAIError  # noqa: E402

IND = {k: v for k, v in pipeline.load("industries.json").items() if not k.startswith("_")}
CO = pipeline.load("demo_company.json")
LOT = {"lot_number": "1-ЗЦП1", "announce_name": "Обслуживание видеонаблюдения", "lot_name": "Услуги",
       "customer": "Школа № 5 города Алматы", "amount": 1_000_000}
CLS = {"relevant": True, "industry": "low_current"}
ENV = {"GEMINI_API_KEY": "x", "GEMINI_MODELS": "a,b", "GROQ_API_KEY": "", "CLASSIFIER_PROVIDER": ""}


def sem(**kw):
    return {"work_fit": 10, "fit_reason": "", "region": "г. Алматы", **kw}


class LLMTests(unittest.TestCase):
    def setUp(self):
        llm._down.clear()
        p = patch.dict(os.environ, ENV); p.start(); self.addCleanup(p.stop)

    def test_parse(self):
        self.assertEqual(llm.parse_json('```json\n{"a":1}\n```'), {"a": 1})
        self.assertEqual(llm.parse_json('Вот: {"a":1} готово'), {"a": 1})
        with self.assertRaises(ValueError):
            llm.parse_json("нет")

    def test_provider_added_by_key_only(self):
        self.assertEqual(llm.candidates("classifier"), [("gemini", "a"), ("gemini", "b")])
        with patch.dict(os.environ, {"GROQ_API_KEY": "y"}):
            self.assertEqual([p for p, _ in llm.candidates("classifier")], ["groq", "gemini", "gemini"])

    def test_fallback_and_cooldown(self):
        used = []

        def call(p, m, _):
            used.append(m)
            if m == "a":
                raise OpenAIError("503")
            return '{"ok":1}'
        self.assertEqual(llm.ask_json("classifier", "", "", lambda d: d, call).model, "b")
        llm.ask_json("classifier", "", "", lambda d: d, call)
        self.assertEqual(used, ["a", "b", "b"])

    def test_all_fail(self):
        with self.assertRaises(llm.LLMError):
            llm.ask_json("classifier", "", "", lambda d: d, lambda *a: "мусор")


class AgentTests(unittest.TestCase):
    def test_classifier_drops_bad_rows(self):
        v = classifier.make_validator({"1", "2", "3"}, set(IND))
        out = v({"lots": [{"id": "1", "industry": "gas", "confidence": 0.9}, {"id": "2", "industry": "space", "confidence": 1},
                          {"id": "3", "industry": "gas", "confidence": 7}, {"id": "99", "industry": "gas", "confidence": 1}]})
        self.assertEqual(list(out), ["1"])

    def test_region_needs_real_quote(self):
        v = scorer.make_validator([LOT])
        row = {"id": "1-ЗЦП1", "work_fit": 9, "region": "г. Алматы", "region_quote": "города Алматы"}
        self.assertEqual(v({"lots": [row]})["1-ЗЦП1"]["region"], "г. Алматы")
        self.assertIsNone(v({"lots": [{**row, "region_quote": "город Астана"}]})["1-ЗЦП1"]["region"])

    def test_score_numbers(self):
        s = scorer.score(LOT, CLS, sem(), CO, IND)
        self.assertEqual(s["security"], {"min": 30000, "max": 50000})
        self.assertEqual(s["score"], 94)
        self.assertIn(scorer.NOT_STATED, " ".join(s["missing"]))

    def test_blockers_cap(self):
        for s in (scorer.score({**LOT, "amount": 90_000_000}, CLS, sem(), CO, IND),
                  scorer.score(LOT, CLS, sem(region="г. Астана"), CO, IND)):
            self.assertLessEqual(s["score"], 30)
            self.assertEqual(s["verdict"], "не подавать")

    def test_unknown_region_and_amount(self):
        s = scorer.score({**LOT, "amount": None}, CLS, sem(region=None), CO, IND)
        self.assertIsNone(s["security"])
        self.assertLess(s["score"], 80)


class ExtractorCriticTests(unittest.TestCase):
    DOC = "Срок оказания услуг в течение 2027 года. Аванс 0 процентов."

    def run_with(self, answers):
        """answers: по роли очередь ответов модели; None = модель недоступна."""
        def ask(role, system, user, validate):
            a = answers[role].pop(0)
            if a is None:
                raise llm.LLMError("нет ответа")
            return llm.Result(validate(a), "p", "m", 1, [])
        return critic.analyse(self.DOC, ask=ask)

    def facts(self, *pairs):
        return {"summary": "s", "facts": [{"kind": "term", "text": t, "quote": q} for t, q in pairs]}

    def test_invented_quote_never_accepted(self):
        bad = self.facts(("нужна лицензия", "лицензия первой категории"))
        r = self.run_with({"extractor": [bad, bad], "critic": []})
        self.assertEqual((r["facts"], len(r["manual"]), r["attempts"]), ([], 1, 2))

    def test_critic_rejects_then_fixed(self):
        r = self.run_with({"extractor": [self.facts(("срок 2028", "в течение 2027 года")),
                                         self.facts(("срок 2027", "в течение 2027 года"))],
                           "critic": [{"checks": [{"i": 0, "ok": False, "problem": "год"}]}, {"checks": [{"i": 0, "ok": True}]}]})
        self.assertEqual([f["text"] for f in r["facts"]], ["срок 2027"])
        self.assertEqual(r["manual"], [])

    def test_critic_down_is_reported(self):
        r = self.run_with({"extractor": [self.facts(("срок", "в течение 2027 года"))], "critic": [None]})
        self.assertFalse(r["critic_ran"])

    def test_quote_matches_whole_words(self):
        self.assertFalse(extractor.quoted("аванс 0 процент", extractor.norm(self.DOC)))


class PortalTests(unittest.TestCase):
    ROW = '<tr><td>1-2</td><td><a href="u">ТОО</a></td><td>123456789012</td><td></td></tr>'

    def page(self, rows, info="из 0 записей"):
        return f'<input value="123456789012"><table id="search-result">{rows}</table>{info}'

    def check(self, page):
        return counterparty.check("123456789012", fetch=lambda *a, **k: page)["status"]

    def test_statuses(self):
        self.assertEqual(self.check(self.page(self.ROW, "из 1 записей")), "listed")
        self.assertEqual(self.check(self.page("")), "clear")

    def test_broken_page_is_not_clear(self):
        for page in ("<h1>Технические работы</h1>", self.page("", ""), '<table id="search-result"></table>из 0 записей'):
            self.assertEqual(self.check(page), "unknown")

    def test_portal_down_retries_then_unknown(self):
        calls = []

        def fetch(*a, **k):
            calls.append(1)
            raise requests.ConnectTimeout()
        r = counterparty.check("123456789012", fetch=fetch)
        self.assertEqual((r["status"], len(calls)), ("unknown", counterparty.TRIES))
        self.assertTrue(all("123456789012" in u for u in r["links"].values()))

    def test_bad_bin(self):
        with self.assertRaises(ValueError):
            counterparty.check("123")

    def test_card_skips_personal_data(self):
        page = "<tr><th>Срок поставки ТРУ</th><td>30 дней</td></tr><tr><th>ФИО представителя</th><td>Иванов</td></tr>"
        self.assertEqual(details.parse_card(page), {"Срок поставки ТРУ": "30 дней"})

    def test_region(self):
        def r(p): return details.region({"Место поставки товара, КАТО": p}, scorer.REGIONS)
        self.assertEqual(r("751110000, г.Алматы, Алмалинский район"), "г. Алматы")
        self.assertEqual(r("270000000, Западно-Казахстанская область, г.Уральск"), "Западно-Казахстанская область")
        self.assertIsNone(r("ул. Астана 5"))


class DocumentTests(unittest.TestCase):
    def test_rejects(self):
        for name, data in (("a.exe", b"x"), ("a.txt", b"  "), ("a.pdf", b"not a pdf"), ("a.docx", b"not a zip")):
            with self.assertRaises(ValueError):
                documents.read(name, data)

    def test_txt(self):
        self.assertEqual(documents.read("a.TXT", "срок 10 дней".encode()), "срок 10 дней")


class PipelineTests(unittest.TestCase):
    def test_retry_missing_failed_and_cache(self):
        con = sqlite3.connect(":memory:"); trace.init(con)
        lots, calls = [{"lot_number": "1"}, {"lot_number": "2"}], []

        def fn(b):
            calls.append([l["lot_number"] for l in b])
            return llm.Result({"1": {"x": 1}} if len(b) == 2 else {}, "p", "m", 1, [])
        args = (con, "r", "c", "v", lots, 5, fn, lambda l, d: d, 9e12, 0)
        self.assertEqual(pipeline.run_agent(*args), ({"1": {"x": 1}}, ["2"]))
        self.assertEqual(calls, [["1", "2"], ["2"]])
        calls.clear(); pipeline.run_agent(*args)
        self.assertEqual(calls, [["2"], ["2"]])

    def test_deadline(self):
        self.assertEqual(details.parse_deadline('Срок окончания приема заявок</label> <input value="2026-12-29 16:00:00">'),
                         "2026-12-29 16:00:00")


if __name__ == "__main__":
    unittest.main()
