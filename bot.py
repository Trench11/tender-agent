"""Telegram-бот: три вопроса, затем карточки лотов. Внутри те же агенты, что и на сайте.
На хостинге работает через webhook, локально: python bot.py (опрос, 60 секунд).
Ответы пользователя держим только в памяти: после перезапуска сервера бот спросит заново."""
import hashlib
import os
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from html import escape

import requests

import extractor
import scorer

ALMATY = timezone(timedelta(hours=5))
MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
TOP = 5
ANY = "Весь Казахстан"
HELLO = ("Здравствуйте! Я подбираю госзакупки под вашу компанию и показываю, что проверить до подачи заявки.\n\n"
         "Ответьте на три коротких вопроса. Это займёт минуту.")
HELP = ("Что я умею:\n/lots - подобрать лоты под вашу компанию\n/example - показать пример\n/help - эта подсказка\n\n"
        "Я только подсказываю. Решаете, подписываете и подаёте заявку вы. Не присылайте сюда ИИН и другие личные данные.")
ERRORS = {"limit": "На сегодня бесплатный лимит закончился. Попробуйте завтра.",
          "busy": "Сейчас много запросов. Попробуйте через минуту.",
          "profile": "Не понял, чем занимается компания. Начните заново: /lots",
          "models": "ИИ сейчас не отвечает. Попробуйте через пару минут.",
          "portal": "Портал goszakup сейчас не отвечает. Откройте лот по кнопке."}
START = [[("Подобрать лоты", "go")], [("Посмотреть пример", "demo")]]
AGAIN = [[("Изменить ответы", "go")]]


def token() -> str:
    return os.getenv("TELEGRAM_BOT_TOKEN", "").strip()


def secret() -> str:
    """Telegram присылает его в заголовке: так отличаем его запросы от чужих."""
    return hashlib.sha256(("webhook:" + token()).encode()).hexdigest()


def tg(method, timeout=20, **body):
    try:
        r = requests.post(f"https://api.telegram.org/bot{token()}/{method}", json=body, timeout=timeout).json()
    except (requests.RequestException, ValueError) as e:
        raise RuntimeError(f"Telegram недоступен: {type(e).__name__}") from None    # в тексте ошибки был бы токен
    if not r.get("ok"):
        raise RuntimeError(f"Telegram {method}: {r.get('error_code')} {r.get('description')}")
    return r["result"]


def when(deadline):
    try:
        d = datetime.fromisoformat(deadline)
    except (TypeError, ValueError):
        return "смотрите на портале"
    return f"{d.day} {MONTHS[d.month - 1]}, {d:%H:%M}"


def card(n, x) -> str:
    out = [f"<b>{n}. {escape(x['name'])}</b>", "",
           f"Сумма: {f'{x['amount']:,.0f} ₸'.replace(',', ' ') if x['amount'] else 'не указана'}",
           f"Заявки до: {when(x['deadline'])}", f"Регион: {escape(x['region'] or 'не указан')}", "",
           f"<b>Почему подходит:</b> {escape(x['reason'])}"]
    if x["missing"]:
        out.append(f"<b>Проверьте:</b> {escape(x['missing'][0])}")
    return "\n".join(out)


def terms(r) -> str:
    out = ["<b>Условия лота</b>", escape(r["summary"]), ""]
    for f in r["facts"]:
        part = f"<b>{escape(extractor.KINDS[f['kind']].capitalize())}:</b> {escape(f['text'])}\n<i>«{escape(f['quote'][:160])}»</i>\n"
        if len("\n".join(out)) + len(part) > 3500:
            out.append("Остальное смотрите на портале.")
            break
        out.append(part)
    if r["manual"]:
        out.append("<b>Не смогли подтвердить, проверьте сами:</b>\n" + "\n".join("- " + escape(f["text"][:120]) for f in r["manual"][:3]))
    return "\n".join(out)


class Bot:
    """digest(ответы | None) и analyse(номер лота) передаёт сайт: у бота нет своей логики подбора."""
    def __init__(self, industries, digest, analyse, api=tg):
        self.industries, self.digest, self.analyse, self.api = industries, digest, analyse, api
        self.chats, self.busy, self.seen, self.lock = {}, set(), [], threading.Lock()

    def say(self, chat, text, rows=None):
        kb = [[{"text": t, "url": d} if d.startswith("http") else {"text": t, "callback_data": d} for t, d in row] for row in rows or []]
        self.api("sendMessage", chat_id=chat, text=text, parse_mode="HTML", link_preview_options={"is_disabled": True},
                 **({"reply_markup": {"inline_keyboard": kb}} if kb else {}))

    def handle(self, update):
        press = update.get("callback_query")
        msg = (press or update).get("message") or {}
        chat = msg.get("chat", {})
        if chat.get("type") != "private":
            return
        with self.lock:         # Telegram повторяет запрос, если сервер просыпался слишком долго
            if update.get("update_id") in self.seen:
                return
            self.seen = [*self.seen[-200:], update.get("update_id")]
        if press:
            try:
                self.api("answerCallbackQuery", callback_query_id=press["id"])
            except RuntimeError:
                pass            # кнопка устарела, на работу это не влияет
        data = press["data"] if press else ""
        try:
            self.route(chat["id"], data, "" if press else (msg.get("text") or "").strip())
        except Exception as e:
            code = getattr(e, "code", "")
            print("bot:", type(e).__name__, code or (e if isinstance(e, RuntimeError) else ""), flush=True)
            self.say(chat["id"], ERRORS.get(code, "Что-то пошло не так. Попробуйте ещё раз: /lots"))

    def route(self, chat, data, text):
        s = self.chats.get(chat, {})
        if text.startswith("/start"):
            self.chats.pop(chat, None)
            return self.say(chat, HELLO, START)
        if text.startswith("/help"):
            return self.say(chat, HELP)
        if text.startswith("/example") or data == "demo":
            self.say(chat, "Пример: компания в Алматы, видеонаблюдение и пожарная сигнализация.")
            return self.lots(chat, None)
        if text.startswith("/lots") or data == "go":
            self.chats[chat] = {}
            return self.say(chat, "<b>1 из 3.</b> Какая у вас отрасль?", [[(v["title"], f"i:{k}")] for k, v in self.industries.items()])
        if data.startswith("i:") and data[2:] in self.industries:
            self.chats[chat] = {"industry": data[2:]}
            names = [ANY, *scorer.REGIONS]
            rows = [[(r, f"r:{i + j}") for j, r in enumerate(names[i:i + 2])] for i in range(0, len(names), 2)]
            return self.say(chat, "<b>2 из 3.</b> Где вы работаете?", rows)
        if data.startswith("r:") and s.get("industry"):
            i = int(data[2:])
            s["regions"] = scorer.REGIONS if i == 0 else [scorer.REGIONS[i - 1]]
            return self.say(chat, "<b>3 из 3.</b> Чем занимается компания? Напишите одним сообщением.\n\n"
                                  "Например: монтаж и обслуживание пожарной сигнализации, видеонаблюдение")
        if data.startswith("t:"):
            return self.once(chat, "Читаю документ и сверяю цитаты. Обычно до 30 секунд.",
                             lambda: self.say(chat, terms(self.analyse(data[2:]))))
        if text and not text.startswith("/") and s.get("regions"):
            s["services"] = text[:1000]
            return self.lots(chat, dict(s))
        self.say(chat, "Чтобы подобрать лоты, ответьте на три вопроса.", START)

    def once(self, chat, wait, work):
        with self.lock:
            if chat in self.busy:
                return
            self.busy.add(chat)
        try:
            self.say(chat, wait)
            work()
        finally:
            self.busy.discard(chat)

    def lots(self, chat, answers):
        def work():
            now = f"{datetime.now(ALMATY):%Y-%m-%d %H:%M:%S}"
            good = [x for x in self.digest(answers)["items"]
                    if x["verdict"] in ("first", "check") and not (x["deadline"] and x["deadline"] < now)]
            if not good:
                return self.say(chat, "Сейчас подходящих лотов нет. Попробуйте другой регион или опишите работы шире.", AGAIN)
            for n, x in enumerate(good[:TOP], 1):
                self.say(chat, card(n, x), [*([[("Показать условия", f"t:{x['id']}")]] if x["can_analyse"] else []),
                                            [("Открыть на goszakup", x["url"])]])
            self.say(chat, f"Подходящих лотов: {len(good)}, показал {min(len(good), TOP)}. "
                           "Решение за вами: я только подсказываю.", AGAIN)
        self.once(chat, "Подбираю лоты. Обычно это до 30 секунд.", work)


def setup(url=""):
    """Команды и описание бота. С адресом сайта ещё и включает webhook."""
    tg("setMyCommands", commands=[{"command": "lots", "description": "Подобрать лоты"},
                                  {"command": "example", "description": "Посмотреть пример"},
                                  {"command": "help", "description": "Что умеет бот"}])
    tg("setMyShortDescription", short_description="Подбираю госзакупки под вашу компанию и показываю, что проверить до заявки.")
    tg("setMyDescription", description="Подбираю лоты goszakup.gov.kz под вашу компанию.\n\nТри вопроса - и вы увидите подходящие лоты, "
                                       "сроки и условия с цитатами из документов.\n\nНажмите «Запустить».")
    if url:
        tg("setWebhook", url=f"{url}/telegram", secret_token=secret(), allowed_updates=["message", "callback_query"], max_connections=5)


def poll(bot, seconds):
    stop, offset = time.time() + seconds, 0
    while time.time() < stop:
        for u in tg("getUpdates", timeout=20, offset=offset, **{"allowed_updates": ["message", "callback_query"]}):
            offset = u["update_id"] + 1
            threading.Thread(target=bot.handle, args=(u,)).start()
        time.sleep(1)


if __name__ == "__main__":
    import app
    setup()
    print("Бот слушает", flush=True)
    poll(app.telegram, int(sys.argv[1]) if len(sys.argv) > 1 else 60)
