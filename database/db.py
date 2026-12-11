import json, os, sqlite3
from contextlib import closing
from datetime import datetime, timezone

PATH = os.getenv("THREATLENS_DB", "threatlens.db")

def _run(sql, args=()):
    with closing(sqlite3.connect(PATH)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, created TEXT, result TEXT)")
        cur = con.execute(sql, args)
        return cur.fetchall(), cur.lastrowid

def save(result):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return _run("INSERT INTO scans(created,result) VALUES(?,?)", (now, json.dumps(result)))[1]

def scans():
    rows, _ = _run("SELECT id,created,result FROM scans ORDER BY id DESC")
    return [{"id": i, "created": c, **json.loads(r)} for i, c, r in rows]

def update(scan):
    data = {k: v for k, v in scan.items() if k not in ("id", "created")}
    _run("UPDATE scans SET result=? WHERE id=?", (json.dumps(data), scan["id"]))

def clear():
    _run("DELETE FROM scans")

def _settings_table():
    _run("CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY, data TEXT)")

def settings():
    _settings_table()
    rows, _ = _run("SELECT data FROM settings WHERE id=1")
    return json.loads(rows[0][0]) if rows else {}

def save_settings(data):
    _settings_table()
    _run("INSERT OR REPLACE INTO settings(id,data) VALUES(1,?)", (json.dumps(data),))
