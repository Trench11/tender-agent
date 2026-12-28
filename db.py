"""SQLite-хранилище лотов. Одна таблица на старте, аналитика строится поверх неё."""
import os
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(os.getenv("TENDERS_DB") or Path(__file__).parent / "data" / "tenders.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS lots (
    lot_number    TEXT PRIMARY KEY,   -- номер лота, например 90514247-ОК1
    announce_id   TEXT,               -- id объявления на портале
    announce_name TEXT,
    customer      TEXT,
    lot_name      TEXT,
    lot_desc      TEXT,
    qty           REAL,
    amount        REAL,               -- сумма, тенге
    method        TEXT,               -- способ закупки
    status        TEXT,
    url           TEXT,
    query         TEXT,               -- по какому запросу нашли
    first_seen    TEXT,               -- когда сборщик увидел лот впервые
    last_seen     TEXT
);
CREATE INDEX IF NOT EXISTS idx_lots_status ON lots(status);
CREATE INDEX IF NOT EXISTS idx_lots_first_seen ON lots(first_seen);
"""


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def upsert_lots(con: sqlite3.Connection, lots: list[dict]) -> int:
    """Сохранить лоты. Возвращает, сколько из них новых."""
    now = datetime.now().isoformat(timespec="seconds")
    new = 0
    for lot in lots:
        exists = con.execute("SELECT 1 FROM lots WHERE lot_number=?", (lot["lot_number"],)).fetchone()
        if exists:
            con.execute("UPDATE lots SET status=?, amount=?, last_seen=? WHERE lot_number=?",
                        (lot["status"], lot["amount"], now, lot["lot_number"]))
        else:
            con.execute(
                "INSERT INTO lots VALUES (:lot_number,:announce_id,:announce_name,:customer,:lot_name,"
                ":lot_desc,:qty,:amount,:method,:status,:url,:query,:first_seen,:last_seen)",
                {**lot, "first_seen": now, "last_seen": now})
            new += 1
    con.commit()
    return new
