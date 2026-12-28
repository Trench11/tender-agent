"""Telegram-бот: три вопроса, затем карточки лотов. Внутри те же агенты, что и на сайте.
На хостинге работает через webhook, локально: python bot.py (опрос, 60 секунд).
Ответы и сохранённые лоты лежат в store.py, списки последней подборки - в памяти."""
import hashlib
import os
import re
import sys
import textwrap
import threading
import time
from datetime import datetime, timedelta, timezone
from html import escape

import requests

import extractor
import scorer

ALMATY = timezone(timedelta(hours=5))
MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
PAGE = 5
NAME = os.getenv("TELEGRAM_BOT_NAME", "tender_agent_kz_bot")
STATUS = {"watch": "Смотрю", "apply": "Подаём заявку", "won": "Выиграли", "lost": "Проиграли", "declined": "Отказались"}
ANY = "Весь Казахстан"
HELLO = ("<b>Здравствуйте!</b>\nПодберу госзакупки под вашу компанию.\n\n"
         "Нужно ответить на три вопроса, это займёт минуту. Ответы запомню, удалить их можно командой /delete.")
HELP = ("<b>Команды</b>\n/lots - подобрать лоты\n/my - мои лоты\n/example - посмотреть пример\n/delete - удалить мои данные\n\n"
        "Я подсказываю, а решаете и подаёте заявку вы.\nНе присылайте сюда ИИН и другие личные данные.")
ERRORS = {"limit": "На сегодня бесплатный лимит закончился. Попробуйте завтра.",
          "busy": "Сейчас много запросов. Попробуйте через минуту.",
          "profile": "Не понял, чем занимается компания. Начните заново: /lots",
          "models": "ИИ сейчас не отвечает. Попробуйте через пару минут.",
          "portal": "Портал goszakup сейчас не отвечает. Откройте лот по кнопке."}
START = [[("Подобрать лоты", "go")], [("Посмотреть пример", "demo")]]
AGAIN = [[("Изменить ответы", "new")]]
# порядок и заголовки разделов в условиях лота
SECTIONS = [("Сроки", ["term"]), ("Место", ["place"]), ("Оплата", ["payment"]), ("Обеспечение", ["security"]), ("Штрафы", ["penalty"]),
            ("Кто может участвовать", ["licence", "experience", "staff", "equipment"]), ("Документы", ["document"]),
            ("Что нужно сделать", ["scope"]), ("Прочее", ["other"])]
ABSENT = {"licence": "лицензия", "experience": "опыт", "staff": "персонал", "penalty": "штрафы", "security": "обеспечение"}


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


def tenge(x) -> str:
    return scorer.money(x) if x else "сумма не указана"


def left(deadline, now=None) -> str:
    try:
        h = (datetime.fromisoformat(deadline).replace(tzinfo=ALMATY) - (now or datetime.now(ALMATY))).total_seconds() / 3600
    except (TypeError, ValueError):
        return ""
    if h < 0:
        return " (приём закончен)"
    return f" (осталось {h:.0f} ч)" if h < 72 else f" (осталось {h / 24:.0f} дн.)"


def closed(deadline) -> str:
    s = left(deadline)
    return s if "закончен" in s else ""


def org(name) -> str:
    """Без «Государственное учреждение» и кавычек: в карточке важно, кто заказчик, а не форма."""
    inner = re.search(r'[«"](.{4,})', name or "")
    clean = re.sub(r'[«»"]', "", inner[1] if inner else name or "не указан")
    return textwrap.shorten(clean, 70, placeholder="...")


def listing(items, start, note="") -> str:
    regions = {x["region"] for x in items}
    one = next(iter(regions)) if len(regions) == 1 else None
    out = [note or f"<b>Подходящих лотов: {len(items)}</b>" + (f", {escape(one)}" if one else ""), "Нажмите номер, чтобы открыть лот.", ""]
    for n, x in enumerate(items[start:start + PAGE], start + 1):
        out += [f"<b>{n}. {escape(textwrap.shorten(x['name'], 90, placeholder='...'))}</b>",
                f"💰 {tenge(x['amount'])}", f"⏳ до {when(x['deadline'])}{closed(x['deadline'])}" if x["deadline"] else "⏳ срок смотрите на портале"]
        if not one:
            out.append(f"📍 {escape(x['region'] or 'регион не указан')}")
        out.append("")
    # совет по отрасли у всех лотов один и тот же, поэтому говорим его один раз
    common = [m for m in items[0]["missing"] if "уточнить, нужно ли" in m and all(m in x["missing"] for x in items)]
    if common:
        out.append(f"<blockquote>Для всех лотов уточните, нужно ли: {escape(common[0].split(':')[0])}</blockquote>")
    return "\n".join(out)


CHECKED = {"clear": "✅ Заказчика нет в реестрах недобросовестных", "listed": "⚠️ Заказчик есть в реестре недобросовестных"}


def card(n, x) -> str:
    out = [f"<b>{n}. {escape(x['name'])}</b>", "", f"💰 {tenge(x['amount'])}",
           f"⏳ до {when(x['deadline'])}{left(x['deadline'])}" if x["deadline"] else "⏳ срок смотрите на портале",
           f"📍 {escape(x['region'] or 'регион не указан')}", f"🏢 {escape(org(x['customer']))}", f"📄 {escape(x['method'] or 'способ не указан')}",
           *([CHECKED[x["customer_check"]["status"]]] if x.get("customer_check") else []),
           "", f"<b>Совпадение с вашей компанией:</b> {x['score']} из 100"]
    if x.get("security"):
        out.append(f"<b>Если попросят обеспечение договора:</b> от {tenge(x['security']['min'])} до {tenge(x['security']['max'])}")
    return "\n".join(out)


def unique(facts) -> list:
    """Модель иногда пишет один факт дважды. Повтор: тот же раздел и цитата, которая целиком входит в другую."""
    kept = []
    for f in sorted(facts, key=lambda f: len(f["quote"])):
        q = extractor.norm(f["quote"])
        if not any(f["kind"] == k["kind"] and extractor.norm(k["quote"]) in q for k in kept):
            kept.append(f)
    return [f for f in facts if any(f is k for k in kept)]


def terms(r) -> str:
    name = (r.get("lot") or {}).get("name") or "Лот"
    out, quotes, facts = [f"<b>Условия: {escape(textwrap.shorten(name, 120, placeholder='...'))}</b>", ""], [], unique(r["facts"])
    for title, kinds in SECTIONS:
        group = [f for f in facts if f["kind"] in kinds][:5]
        if group:
            out += [f"<b>{title}</b>", *("• " + escape(textwrap.shorten(f["text"], 200, placeholder="...")) for f in group), ""]
            quotes += [f["quote"] for f in group]
    if r["manual"]:
        out += ["<b>Проверьте сами, не смогли подтвердить</b>", *("• " + escape(f["text"][:150]) for f in r["manual"][:3]), ""]
    absent = [ABSENT[k] for k in r.get("absent", [])]
    if absent:
        out += [f"<b>В карточке лота не указано:</b> {', '.join(absent)}. Смотрите техзадание.", ""]
    text = "\n".join(out)[:3000]
    body = ""
    for q in dict.fromkeys(quotes):
        line = f"«{escape(q[:200])}»\n"
        if len(text) + len(body) + len(line) > 3900:
            break
        body += line
    return text + (f"<blockquote expandable><b>Откуда это взято</b>\n{body.strip()}</blockquote>" if body else "")


class Bot:
    """digest(ответы | None) и analyse(номер лота) передаёт сайт: у бота нет своей логики подбора."""
    def __init__(self, industries, digest, analyse, api=tg, store=None, remember=None):
        self.industries, self.digest, self.analyse, self.api = industries, digest, analyse, api
        self.store, self.remember = store, remember
        self.chats, self.busy, self.seen, self.lock = {}, set(), [], threading.Lock()

    def say(self, chat, text, rows=None, edit=None):
        """edit - номер сообщения, которое меняем на месте, чтобы не засорять переписку."""
        kb = [[{"text": t, "url": d} if d.startswith("http") else {"text": t, "callback_data": d} for t, d in row] for row in rows or []]
        body = {"chat_id": chat, "text": text, "parse_mode": "HTML", "link_preview_options": {"is_disabled": True},
                **({"reply_markup": {"inline_keyboard": kb}} if kb else {})}
        if edit:
            try:
                return self.api("editMessageText", message_id=edit, **body)
            except RuntimeError as e:
                if "not modified" in str(e):
                    return None
        return self.api("sendMessage", **body)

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
            self.route(chat["id"], data, "" if press else (msg.get("text") or "").strip(), msg.get("message_id") if press else None)
        except Exception as e:
            code = getattr(e, "code", "")
            print("bot:", type(e).__name__, code or (e if isinstance(e, RuntimeError) else ""), flush=True)
            self.say(chat["id"], ERRORS.get(code, "Что-то пошло не так. Попробуйте ещё раз: /lots"))

    def route(self, chat, data, text, mid=None):
        s = self.chats.get(chat, {})
        if self.store and (done := self.account(chat, data, text, mid)):
            return done
        if text.startswith("/start"):
            self.chats.pop(chat, None)
            return self.say(chat, HELLO, START)
        if text.startswith("/help"):
            return self.say(chat, HELP)
        if text.startswith("/example") or data == "demo":
            return self.lots(chat, None, "Показываю пример: компания из Алматы, сигнализация и видеонаблюдение. Подбираю лоты...")
        if text.startswith("/lots") or data in ("go", "new"):
            self.chats[chat] = {}
            return self.say(chat, "<b>Вопрос 1 из 3</b>\nКакая у вас отрасль?", [[(v["title"], f"i:{k}")] for k, v in self.industries.items()])
        if data.startswith("i:") and data[2:] in self.industries:
            self.chats[chat] = {"industry": data[2:]}
            names = [ANY, *scorer.REGIONS]
            rows = [[(r, f"r:{i + j}") for j, r in enumerate(names[i:i + 2])] for i in range(0, len(names), 2)]
            return self.say(chat, "<b>Вопрос 2 из 3</b>\nГде вы работаете?", rows, mid)
        if data.startswith("r:") and s.get("industry"):
            i = int(data[2:])
            s["regions"] = scorer.REGIONS if i == 0 else [scorer.REGIONS[i - 1]]
            return self.say(chat, "<b>Вопрос 3 из 3</b>\nЧем занимается компания? Напишите одним сообщением, можно коротко.\n\n"
                                  "<i>Например: монтаж пожарной сигнализации, видеонаблюдение</i>", None, mid)
        if data.startswith(("p:", "l:")):
            items, at = s.get("items") or [], int(data[2:])
            if at >= len(items):
                return self.say(chat, "Этот список устарел. Подберите лоты заново.", START)
            return self.page(chat, at, mid) if data[0] == "p" else self.open(chat, at, mid)
        if data.startswith("t:"):
            return self.once(chat, "Читаю условия лота, это до 30 секунд...",
                             lambda: self.say(chat, terms(self.analyse(data[2:]))))
        if text and not text.startswith("/") and s.get("regions"):
            s["services"] = text[:1000]
            self.keep(chat, s)
            return self.lots(chat, dict(s))
        self.say(chat, "Чтобы подобрать лоты, ответьте на три вопроса.", START)

    def keep(self, chat, s):
        """Профиль в том же виде, что у формы на сайте. Сбой базы не мешает подобрать лоты."""
        if not self.store:
            return
        try:
            self.store.save_profile(chat, {"services": s["services"], "industries": [s["industry"]], "home": s["regions"]})
        except Exception as e:
            print("bot: профиль не сохранён,", type(e).__name__, flush=True)

    def account(self, chat, data, text, mid):
        """Вход на сайт, прошлые ответы, свои лоты, удаление данных. True, если сообщение обработано."""
        st = self.store
        if text.startswith("/start in_"):
            code = text[len("/start in_"):].strip()
            number = st.login_number(code)
            if not number:
                self.say(chat, "Ссылка для входа устарела. Нажмите «Войти» на сайте ещё раз.")
            else:
                self.say(chat, f"<b>Вход на сайт Tender Agent</b>\nНа сайте показано число <b>{number}</b>?\n\n"
                               "Если вы не открывали сайт сами, нажмите «Нет».", [[("Да, войти", f"in:{code}")], [("Нет, это не я", "no")]])
            return True
        if data.startswith("in:"):
            ok = st.login_confirm(data[3:], chat)
            self.say(chat, "✅ Готово, вернитесь на сайт." if ok else "Ссылка для входа устарела. Нажмите «Войти» на сайте ещё раз.", None, mid)
            return True
        if data == "no":
            self.say(chat, "Вход отменён.", None, mid)
            return True
        if text.startswith("/lots") or data == "go":
            p = st.profile(chat)
            if not p or not p.get("industries") or p["industries"][0] not in self.industries:
                return False
            where = ANY if len(p["home"]) == len(scorer.REGIONS) else ", ".join(p["home"]) or "регион не указан"
            self.say(chat, f"<b>Подобрать по прошлым ответам?</b>\n\n{escape(self.industries[p['industries'][0]]['title'])}\n"
                           f"📍 {escape(textwrap.shorten(where, 200, placeholder='...'))}\n{escape(p['services'][:300])}",
                     [[("Да, подобрать", "same")], [("Ответить заново", "new")]])
            return True
        if data == "same" and (p := st.profile(chat)):
            self.lots(chat, {"industry": p["industries"][0], "regions": p["home"], "services": p["services"]})
            return True
        if data.startswith("s:"):
            self.remember(chat, data[2:])
            self.say(chat, "⭐ Сохранил. Все сохранённые: /my")
            return True
        if text.startswith("/my") or data == "my":
            mine = st.lots(chat)[:8]
            out = ["<b>Мои лоты</b>", ""]
            for n, x in enumerate(mine, 1):
                out += [f"<b>{n}. {escape(textwrap.shorten(x['name'], 90, placeholder='...'))}</b>", f"{STATUS[x['status']]} · {tenge(x['amount'])}"
                        + (f" · до {when(x['deadline'])}" if x["deadline"] else ""), ""]
            self.say(chat, "\n".join(out) + "Нажмите номер, чтобы изменить статус." if mine else "Сохранённых лотов пока нет. Откройте лот и нажмите «Сохранить».",
                     [[(str(n), f"m:{x['id']}") for n, x in enumerate(mine, 1)]] if mine else START, mid)
            return True
        if data.startswith("m:"):
            x = next((x for x in st.lots(chat) if x["id"] == data[2:]), None)
            if x:
                self.say(chat, f"<b>{escape(x['name'])}</b>\nСейчас: {STATUS[x['status']]}",
                         [*([(t, f"st:{k}:{x['id']}")] for k, t in STATUS.items() if k != x["status"]),
                          [("Убрать из списка", f"st::{x['id']}")], [("Открыть на goszakup", x["url"])], [("← Мои лоты", "my")]], mid)
            return True
        if data.startswith("st:"):
            _, status, lot = data.split(":", 2)
            self.remember(chat, lot, status)
            return self.account(chat, "my", "", mid)
        if text.startswith("/delete"):
            self.say(chat, "Удалить ваши ответы, сохранённые лоты и вход на сайт? Вернуть их будет нельзя.", [[("Удалить всё", "del")], [("Оставить", "my")]])
            return True
        if data == "del":
            st.forget(chat)
            self.chats.pop(chat, None)
            self.say(chat, "Все ваши данные удалены.", None, mid)
            return True
        return False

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

    def lots(self, chat, answers, wait="Подбираю лоты, это до 30 секунд..."):
        def work():
            now = f"{datetime.now(ALMATY):%Y-%m-%d %H:%M:%S}"
            # «из одного источника»: поставщика приглашает заказчик, подать заявку самому нельзя
            can = [x for x in self.digest(answers)["items"] if (answers is None or not (x["deadline"] and x["deadline"] < now))
                   and "одного источника" not in (x["method"] or "").lower()]
            good, note = [x for x in can if x["verdict"] in ("first", "check")], ""
            if answers is None and any(x["deadline"] and x["deadline"] < now for x in good):
                note = f"<b>Пример: лотов {len(good)}</b>\nУ части приём заявок уже закончен, они показаны для примера."
            if not good:        # вместо пустого ответа показываем ближайшее и честно говорим, чем оно не подходит
                good = sorted((x for x in can if x["work_fit"] >= 5), key=lambda x: -x["work_fit"])
                note = f"<b>В вашем регионе подходящих лотов сейчас нет</b>\nВот похожие работы, где регион другой или не указан: {len(good)}."
            if not good:
                return self.say(chat, f"<b>Подходящих лотов сейчас нет</b>\nВ вашей отрасли открыто: {len(can)}, но работы там другие. "
                                      "Попробуйте описать услуги подробнее.", AGAIN)
            self.chats[chat] = {"items": good, "note": note}
            self.page(chat, 0)
        self.once(chat, wait, work)

    def page(self, chat, start, mid=None):
        items = self.chats[chat]["items"]
        nums = [(str(i + 1), f"l:{i}") for i in range(start, min(start + PAGE, len(items)))]
        nav = [("← Назад", f"p:{start - PAGE}")] if start else []
        nav += [("Ещё лоты →", f"p:{start + PAGE}")] if start + PAGE < len(items) else []
        self.say(chat, listing(items, start, self.chats[chat].get("note", "")), [nums, *([nav] if nav else []), *AGAIN], mid)

    def open(self, chat, i, mid=None):
        x = self.chats[chat]["items"][i]
        self.say(chat, card(i + 1, x), [*([[("Показать условия", f"t:{x['id']}")]] if x["can_analyse"] else []),
                                        *([[("⭐ Сохранить", f"s:{x['id']}")]] if self.store else []),
                                        [("Открыть на goszakup", x["url"])], [("← К списку", f"p:{i // PAGE * PAGE}")]], mid)


def setup(url=""):
    """Команды и описание бота. С адресом сайта ещё и включает webhook."""
    tg("setMyCommands", commands=[{"command": "lots", "description": "Подобрать лоты"},
                                  {"command": "my", "description": "Мои лоты"},
                                  {"command": "example", "description": "Посмотреть пример"},
                                  {"command": "delete", "description": "Удалить мои данные"},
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
