"""Вход, профиль и свои лоты: SQLite во временной папке, Telegram подменён."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
from fastapi.testclient import TestClient  # noqa: E402

import app  # noqa: E402
import bot  # noqa: E402
import store  # noqa: E402

LOT = {"name": "Монтаж", "customer": "ГУ", "amount": 5.0, "url": "https://goszakup.gov.kz/x", "deadline": None}


class StoreTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"USERS_DB": os.path.join(tempfile.mkdtemp(), "u.db"), "TELEGRAM_BOT_TOKEN": "x"})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("DATABASE_URL", None)
        self.sent = []
        self.bot = bot.Bot(app.INDUSTRIES, lambda a: {"items": []}, None, lambda m, **b: self.sent.append(b), store=store, remember=app.remember)
        self.c = TestClient(app.app)

    def do(self, text="", data="", chat=7):
        self.bot.route(chat, data, text, 1 if data else None)
        return self.sent[-1]

    def sign_in(self, chat=7):
        r = self.c.post("/api/login").json()
        code = r["link"].split("start=")[1]
        self.assertFalse(self.c.post("/api/login/check").json()["ok"])
        self.assertIn(r["number"], self.do("/start " + code, chat=chat)["text"])
        self.do(data="in:" + code[3:], chat=chat)
        return code

    def test_login_only_in_the_same_browser_and_once(self):
        code = self.sign_in()
        self.assertFalse(TestClient(app.app).post("/api/login/check").json()["ok"])
        self.assertTrue(self.c.post("/api/login/check").json()["ok"])
        self.assertTrue(self.c.get("/api/me").json()["signed"])
        self.assertIn("устарела", self.do("/start " + code)["text"])
        self.c.post("/api/logout")
        self.assertFalse(self.c.get("/api/me").json()["signed"])

    def test_lots_are_private_and_shared_with_bot(self):
        self.assertEqual(self.c.post("/api/my", json={"lot": "1", "status": "watch"}).status_code, 401)
        self.sign_in()
        self.c.post("/api/login/check")
        store.save_lot(7, "1", "watch", LOT)
        store.save_lot(8, "2", "watch", LOT)
        r = self.c.post("/api/my", json={"lot": "1", "status": "won"}).json()
        self.assertEqual([(x["id"], x["status"]) for x in r["lots"]], [("1", "won")])
        self.assertIn("Выиграли", self.do("/my")["text"])
        self.do(data="st:lost:1")
        self.assertEqual(store.lots(7)[0]["status"], "lost")
        self.assertEqual(self.c.post("/api/my", json={"lot": "1", "status": "hack"}).status_code, 422)

    def test_profile_from_bot_reaches_site_and_can_be_deleted(self):
        self.do(data="new"), self.do(data="i:gas"), self.do(data="r:2"), self.do("монтаж")
        self.sign_in()
        self.c.post("/api/login/check")
        self.assertEqual(self.c.get("/api/me").json()["profile"], {"services": "монтаж", "industries": ["gas"], "home": ["г. Астана"]})
        self.assertIn("прошлым ответам", self.do("/lots")["text"])
        self.do(data="del")
        self.assertIsNone(store.profile(7))
        self.assertFalse(self.c.get("/api/me").json()["signed"])


if __name__ == "__main__":
    unittest.main()
