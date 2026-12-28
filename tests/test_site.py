"""Офлайн-тесты сайта: база из демо-среза, модели и портал подменены."""
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import requests  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import app  # noqa: E402
import db  # noqa: E402
import llm  # noqa: E402
import counterparty
import registry


class SiteTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(d.cleanup)
        for p in (patch.object(db, "DB_PATH", Path(d.name) / "t.db"), patch.object(app, "HOSTED", True),
                  patch.dict(app._used, {"day": "", "n": 0})):
            p.start(); self.addCleanup(p.stop)
        self.c = TestClient(app.app)
        self.demo = self.c.get("/api/state").json()["demo"]

    def test_demo_digest_is_free(self):
        with patch.object(llm, "ask_json", side_effect=AssertionError("модель не нужна")):
            r = self.c.post("/api/digest", json=self.demo).json()
        self.assertGreater(len(r["items"]), 0)
        self.assertEqual((r["left"], app._used["n"]), (0, 0))

    def test_daily_limit(self):
        with patch.object(app, "DAILY_RUNS", 0):
            r = self.c.post("/api/digest", json={**self.demo, "services": "другое"})
        self.assertEqual((r.status_code, r.json()), (429, {"error": "limit"}))

    def test_bad_input(self):
        self.assertEqual(self.c.post("/api/digest", json={**self.demo, "industries": ["x"]}).json(), {"error": "profile"})
        self.assertEqual(self.c.post("/api/digest", json={**self.demo, "amount_min": 9e12}).json(), {"error": "amounts"})
        self.assertEqual(self.c.post("/api/analyse", data={"lot": ""}).json(), {"error": "nothing"})
        self.assertEqual(self.c.post("/api/analyse", files={"file": ("a.exe", b"x")}).json(), {"error": "file_bad"})
        self.assertEqual(self.c.post("/api/check", json={"bin": "12"}).json(), {"error": "bin"})

    def test_company_found_by_name_without_people(self):
        row = lambda *c: "<tr>" + "".join(f"<td>{x}</td>" for x in c) + "</tr>"
        page = '<table id="search-result">' + row("1", "Филиал ТОО Ромашка в Астане", "111111111111", "", "") + row("2", "ТОО Ромашка", "222222222222", "", "") \
            + row("3", "ИП Ромашка", "", "333333333333", "") + "</table>"
        real = counterparty.find
        with patch("app.HOSTED", False), patch("app.counterparty.find", lambda name: real(name, lambda *a, **k: page)):
            r = self.c.post("/api/company", json={"name": "Ромашка"}).json()["found"]
        self.assertEqual([x["bin"] for x in r], ["222222222222", "111111111111"])

    def test_hosted_uses_registry_copy(self):
        data = {"at": "2026-12-28", "rnu": {"111140000001": 'ТОО "Плохой Подрядчик"'}, "rnu_quasi": {}}
        with patch("app.HOSTED", True), patch("registry._copy", data), patch("requests.request", side_effect=AssertionError("без портала")):
            found = self.c.post("/api/company", json={"name": "тоо плохой подряд"}).json()
            self.assertEqual(found["found"][0]["bin"], "111140000001")
            self.assertEqual(self.c.post("/api/check", json={"bin": "111140000001"}).json()["status"], "listed")
            self.assertEqual(self.c.post("/api/check", json={"bin": "222240000002"}).json()["status"], "clear")
            self.assertEqual(self.c.post("/api/check", json={"bin": "931014301516"}).json()["status"], "unknown")
        self.assertFalse(registry.is_company("931014301516"))

    def test_portal_down_is_unknown(self):
        with patch("app.HOSTED", False), patch("requests.request", side_effect=requests.ConnectTimeout()), patch("details.time.sleep"):
            r = self.c.post("/api/check", json={"bin": "123456789012"}).json()
        self.assertEqual(r["status"], "unknown")
        self.assertIsNone(r["registries"][0]["found"])

    def test_upload_text_not_logged(self):
        def ask(role, system, user, validate):
            data = {"summary": "s", "facts": [{"kind": "term", "text": "10 дней", "quote": "секретный срок 10 дней"}]} \
                if role == "extractor" else {"checks": [{"i": 0, "ok": True}]}
            return llm.Result(validate(data), "p", "m", 1, [])
        real = app.critic.analyse
        with patch.object(app.critic, "analyse", lambda text, log: real(text, log, ask)):
            r = self.c.post("/api/analyse", files={"file": ("a.txt", "секретный срок 10 дней".encode())}).json()
        self.assertEqual(len(r["facts"]), 1)
        con = app.connect()
        self.assertFalse([x for x in con.execute("SELECT decision FROM trace") if "секретный" in (x[0] or "")])
        con.close()

    def test_health_answers_head(self):
        self.assertEqual(self.c.head("/healthz").status_code, 200)

    def test_headers(self):
        self.assertIn("default-src 'self'", self.c.get("/").headers["content-security-policy"])


class TextTests(unittest.TestCase):
    def test_every_label_translated(self):
        js, html = ((ROOT / "static" / f).read_text(encoding="utf-8") for f in ("app.js", "index.html"))
        ru, en = js.split("  en: {")[0], js.split("  en: {")[1].split("\n};")[0]
        keys = [set(re.findall(r"(?:^|[ {])(\w+): (?=[\"n(d])", s, re.M)) for s in (ru, en)]
        self.assertEqual(keys[0] ^ keys[1], set())
        self.assertEqual(set(re.findall(r'data-t="(\w+)"', html)) - keys[0], set())
        self.assertEqual({"k_" + k for k in app.extractor.KINDS} - keys[0], set())


if __name__ == "__main__":
    unittest.main()
