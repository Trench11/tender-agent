"""Постоянные данные пользователей: профиль, свои лоты, вход. PostgreSQL по DATABASE_URL, без него файл SQLite.
Храним номер чата Telegram, но не имя и не телефон. Коды входа и сессии лежат только в виде хеша."""
import hashlib
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

STATUSES = ("watch", "apply", "won", "lost", "declined")
LOGIN_SECONDS, SESSION_SECONDS = 600, 30 * 86400
SCHEMA = ["CREATE TABLE IF NOT EXISTS users (chat_id BIGINT PRIMARY KEY, profile TEXT)",
          "CREATE TABLE IF NOT EXISTS my_lots (chat_id BIGINT, lot TEXT, status TEXT, info TEXT, updated DOUBLE PRECISION, PRIMARY KEY (chat_id, lot))",
          "CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, chat_id BIGINT, expires DOUBLE PRECISION)",
          "CREATE TABLE IF NOT EXISTS logins (code TEXT PRIMARY KEY, browser TEXT, number TEXT, chat_id BIGINT, expires DOUBLE PRECISION)"]
_ready = set()


def permanent() -> bool:
    return bool(os.getenv("DATABASE_URL"))


@contextmanager
def session():
    """Одно соединение на действие: бесплатная база засыпает и рвёт долгие соединения."""
    url = os.getenv("DATABASE_URL")
    if url:
        import psycopg
        from psycopg.rows import dict_row
        con = psycopg.connect(url, connect_timeout=15, row_factory=dict_row)
    else:
        url = os.getenv("USERS_DB") or str(Path(__file__).parent / "data" / "users.db")
        Path(url).parent.mkdir(exist_ok=True)
        con = sqlite3.connect(url, timeout=10)
        con.row_factory = sqlite3.Row

    def run(sql, *args):
        return con.execute(sql.replace("?", "%s") if permanent() else sql, args)
    try:
        if url not in _ready:
            for s in SCHEMA:
                run(s)
            _ready.add(url)
        yield run
        con.commit()
    finally:
        con.close()


def _hash(x: str) -> str:
    return hashlib.sha256((x or "").encode()).hexdigest()


# --- вход: сайт выдаёт код, человек подтверждает его в боте, сайт меняет подтверждённый код на сессию

def login_start():
    code, browser, number = secrets.token_urlsafe(16), secrets.token_urlsafe(24), str(secrets.randbelow(9000) + 1000)
    with session() as run:
        run("DELETE FROM logins WHERE expires < ?", time.time())
        run("DELETE FROM sessions WHERE expires < ?", time.time())
        if run("SELECT COUNT(*) AS n FROM logins").fetchone()["n"] > 500:
            raise RuntimeError("слишком много входов сразу")
        run("INSERT INTO logins VALUES (?,?,?,NULL,?)", _hash(code), _hash(browser), number, time.time() + LOGIN_SECONDS)
    return code, browser, number


def login_number(code):
    with session() as run:
        r = run("SELECT number FROM logins WHERE code=? AND chat_id IS NULL AND expires > ?", _hash(code), time.time()).fetchone()
    return r["number"] if r else None


def login_confirm(code, chat) -> bool:
    with session() as run:
        return run("UPDATE logins SET chat_id=? WHERE code=? AND chat_id IS NULL AND expires > ?", chat, _hash(code), time.time()).rowcount == 1


def login_finish(browser):
    """Токен сессии, если вход подтвердили именно для этого браузера."""
    with session() as run:
        r = run("SELECT code, chat_id FROM logins WHERE browser=? AND chat_id IS NOT NULL AND expires > ?", _hash(browser), time.time()).fetchone()
        if not r or run("DELETE FROM logins WHERE code=?", r["code"]).rowcount != 1:
            return None
        token = secrets.token_urlsafe(32)
        run("INSERT INTO sessions VALUES (?,?,?)", _hash(token), r["chat_id"], time.time() + SESSION_SECONDS)
    return token


def who(token):
    if not token:
        return None
    with session() as run:
        r = run("SELECT chat_id FROM sessions WHERE token=? AND expires > ?", _hash(token), time.time()).fetchone()
    return r["chat_id"] if r else None


def logout(token):
    with session() as run:
        run("DELETE FROM sessions WHERE token=?", _hash(token))


# --- данные компании

def profile(chat):
    with session() as run:
        r = run("SELECT profile FROM users WHERE chat_id=?", chat).fetchone()
    return json.loads(r["profile"]) if r and r["profile"] else None


def save_profile(chat, p: dict):
    with session() as run:
        run("INSERT INTO users VALUES (?,?) ON CONFLICT (chat_id) DO UPDATE SET profile=excluded.profile", chat, json.dumps(p, ensure_ascii=False))


def lots(chat) -> list:
    with session() as run:
        return [{"id": r["lot"], "status": r["status"], **json.loads(r["info"])}
                for r in run("SELECT * FROM my_lots WHERE chat_id=? ORDER BY updated DESC LIMIT 200", chat).fetchall()]


def save_lot(chat, lot, status, info: dict):
    """Сведения о лоте копируем: общий набор лотов меняется, а история должна остаться."""
    if status not in STATUSES:
        raise ValueError(status)
    with session() as run:
        run("INSERT INTO my_lots VALUES (?,?,?,?,?) ON CONFLICT (chat_id, lot) DO UPDATE SET status=excluded.status, updated=excluded.updated",
            chat, lot, status, json.dumps(info, ensure_ascii=False), time.time())


def set_status(chat, lot, status) -> bool:
    with session() as run:
        if not status:
            return run("DELETE FROM my_lots WHERE chat_id=? AND lot=?", chat, lot).rowcount == 1
        if status not in STATUSES:
            raise ValueError(status)
        return run("UPDATE my_lots SET status=?, updated=? WHERE chat_id=? AND lot=?", status, time.time(), chat, lot).rowcount == 1


def forget(chat):
    with session() as run:
        for t in ("users", "my_lots", "sessions", "logins"):
            run(f"DELETE FROM {t} WHERE chat_id=?", chat)
