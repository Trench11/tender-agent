"""Офлайн-тесты бота: Telegram и агенты подменены."""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))
from fastapi.testclient import TestClient  # noqa: E402

import app  # noqa: E402
import bot  # noqa: E402

LOT = {"id": "1-ЗЦП1", "name": "Ремонт <b> сетей", "amount": 1234567.0, "deadline": "2999-01-02 18:00:00", "region": None, "reason": "a & b",
       "missing": ["Допуск: в лоте не указано, уточнить, нужно ли"], "score": 94, "work_fit": 9, "customer": 'ГУ "Аппарат акима"', "method": "Запрос ценовых предложений", "verdict": "first", "url": "https://goszakup.gov.kz/x", "can_analyse": True}


class BotTests(unittest.TestCase):
    def setUp(self):
        self.sent, self.asked, self.n, self.items = [], [], 0, [LOT]
        self.bot = bot.Bot(app.INDUSTRIES, self.digest, lambda lot: {"summary": lot, "facts": [{"kind": "term", "text": "t", "quote": "q"}], "manual": []},
                           lambda method, **b: self.sent.append(b) if "text" in b else None)

    def digest(self, answers):
        self.asked.append(answers)
        return {"items": self.items}

    def do(self, text="", press="", kind="private", update_id=None):
        self.n += 1
        msg = {"chat": {"id": 7, "type": kind}, "text": text, "message_id": 5}
        self.bot.handle({"update_id": update_id or self.n, **({"callback_query": {"id": "1", "data": press, "message": msg}} if press else {"message": msg})})
        return self.sent[-1]["text"] if self.sent else ""

    def test_three_questions_then_cards(self):
        self.assertIn("Здравствуйте", self.do("/start"))
        self.assertIn("1 из 3", self.do(press="go"))
        self.assertIn("2 из 3", self.do(press="i:gas"))
        self.assertIn("3 из 3", self.do(press="r:2"))
        self.do("монтаж газопроводов")
        self.assertEqual(self.asked, [{"industry": "gas", "regions": ["г. Астана"], "services": "монтаж газопроводов"}])
        self.assertEqual(self.sent[-1]["text"].count("уточните, нужно ли"), 1)
        text = self.do(press="l:0")
        self.assertEqual(self.sent[-1]["message_id"], 5)        # карточка открывается в том же сообщении
        self.assertIn("Ремонт &lt;b&gt; сетей", text)
        self.assertIn("1 234 567 ₸", text)
        self.assertIn("2 января, 18:00", text)
        self.assertIn("«q»", self.do(press="t:1-ЗЦП1"))

    def test_weak_and_expired_are_hidden(self):
        self.items = [{**LOT, "verdict": "weak", "work_fit": 3}, {**LOT, "deadline": "2020-01-01 00:00:00"}, {**LOT, "method": "Из одного источника"}]
        with patch.object(self.bot, "digest", lambda answers: {"items": self.items}):
            self.do("/start"), self.do(press="go"), self.do(press="i:gas"), self.do(press="r:2")
            self.assertIn("Подходящих лотов сейчас нет", self.do("ремонт сетей"))

    def test_example_marks_expired(self):
        self.items = [{**LOT, "deadline": "2020-01-01 00:00:00"}]
        text = self.do("/example")
        self.assertIn("показаны для примера", text)
        self.assertIn("приём закончен", text)

    def test_text_or_old_button_without_profile_offers_start(self):
        self.assertIn("три вопроса", self.do("привет"))
        self.assertIn("три вопроса", self.do(press="r:1"))
        self.assertIn("устарел", self.do(press="l:3"))
        self.assertEqual(self.asked, [])

    def test_other_region_instead_of_empty(self):
        self.items = [{**LOT, "verdict": "skip"}]
        self.assertIn("В вашем регионе подходящих", self.do("/example"))
        self.items = [{**LOT, "verdict": "skip", "work_fit": 2}]
        self.assertIn("работы там другие", self.do("/example"))

    def test_pages_and_no_repeats(self):
        self.items = [LOT] * 7
        self.do("/example")
        self.assertIn("Ещё лоты", str(self.sent[-1]["reply_markup"]))
        self.assertIn("<b>7. ", self.do(press="p:5"))
        fact = lambda q: {"kind": "term", "text": q, "quote": q}
        self.assertEqual([f["quote"] for f in bot.unique([fact("до 1 мая"), fact("Срок: до 1 мая"), fact("за 2 дня")])], ["до 1 мая", "за 2 дня"])

    def test_groups_and_repeats_ignored(self):
        self.do("/start", kind="group")
        self.assertEqual(self.sent, [])
        self.do("/start", update_id=99); self.do("/start", update_id=99)
        self.assertEqual(len(self.sent), 1)

    def test_known_error_is_explained(self):
        with patch.object(self.bot, "digest", side_effect=app.Fail("limit")):
            self.assertIn("лимит", self.do("/example"))
        self.assertEqual(self.bot.busy, set())

    def test_webhook_needs_secret(self):
        c = TestClient(app.app)
        with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": "1:x"}), patch.object(app.telegram, "handle") as h:
            self.assertEqual(c.post("/telegram", json={}).status_code, 403)
            self.assertEqual(c.post("/telegram", json={}, headers={"X-Telegram-Bot-Api-Secret-Token": bot.secret()}).status_code, 200)
            h.assert_called_once()
        with patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": ""}):
            self.assertEqual(c.post("/telegram", json={}, headers={"X-Telegram-Bot-Api-Secret-Token": bot.secret()}).status_code, 403)


if __name__ == "__main__":
    unittest.main()
