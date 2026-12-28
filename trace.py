"""Журнал решений: каждая строка отвечает, какой агент что решил по лоту, какой моделью и почему."""
import json
from datetime import datetime

SCHEMA = """
CREATE TABLE IF NOT EXISTS trace (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT, run_id TEXT, lot_number TEXT, agent TEXT,
    version TEXT,       -- версия агента и профиль: сменились, значит считаем заново
    status TEXT,        -- ok | failed
    provider TEXT, model TEXT, ms INTEGER,
    decision TEXT,      -- JSON
    note TEXT           -- сбои моделей до успешного ответа, текст ошибки
);
CREATE INDEX IF NOT EXISTS idx_trace_lot ON trace(lot_number, agent, version, status);
"""


def init(con):
    con.executescript(SCHEMA)


def log(con, run_id, lot_number, agent, version, status, decision=None, res=None, note=""):
    con.execute(
        "INSERT INTO trace (ts,run_id,lot_number,agent,version,status,provider,model,ms,decision,note) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (datetime.now().isoformat(timespec="seconds"), run_id, lot_number, agent, version, status,
         res.provider if res else None, res.model if res else None, res.ms if res else None,
         json.dumps(decision, ensure_ascii=False) if decision is not None else None,
         note or ("; ".join(res.errors) if res else "")))


def last_ok(con, lot_number, agent, version):
    row = con.execute("SELECT decision FROM trace WHERE lot_number=? AND agent=? AND version=? AND status='ok' "
                      "ORDER BY id DESC LIMIT 1", (lot_number, agent, version)).fetchone()
    return json.loads(row[0]) if row else None
