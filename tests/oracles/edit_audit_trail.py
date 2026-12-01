"""Oracles of edit-audit-trail: the edit log files (edits_YYYYMMDD.jsonl in the work folder's editlog, one JSON
line per logged change) read here, the backup folder listed with os, and P6's PROJECT row read with SQL. The
entries of the project are those of this database (file name) that name it (project, proj_id, stale or
stale_projects) or are restores; a change is undone when a later restore copied back a backup taken before it.
The project is stale while an entry recorded under its current last_schedule_date is not undone. The golden run
seeds two writes on DEMO-SS225 (make_demo.seed_edit_log, through the harness setup seed_edit_log): the log then
holds only them and the build's backups carry a fixed stamp."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime

CAP_LOG, CAP_BACKUPS = 20, 10
STAMP = re.compile(r"_(\d{8}_\d{6})(?:_([a-z_]+?))?(?:_\d+)?\.db$", re.I)


def _iso(ts):
    """A server timestamp as 4.0 tool results give it: ISO with T (the edit log keeps the space form)."""
    return ts[:10] + "T" + ts[11:] if ts and len(ts) > 10 and ts[10] == " " else ts


def _entries(o) -> list[dict]:
    folder, db, out = os.path.join(o.work, "editlog"), os.path.basename(o.db).lower(), []
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not re.fullmatch(r"edits_\d{8}\.jsonl", name):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            for line in fh:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if isinstance(e, dict) and "ts" in e and str(e.get("db", "")).lower() == db:
                    out.append(e)
    out.sort(key=lambda e: e["ts"])
    return out


def _undone(entries):
    wins = [(e.get("backup_copied_at") or e["backup_taken_at"], e["ts"]) for e in entries
            if e.get("operation") == "restore_backup" and e.get("backup_taken_at")]
    return lambda e: e.get("operation") != "restore_backup" and any(a < e["ts"] < b for a, b in wins)


def _project_rows(o) -> list[dict]:
    es = _entries(o)
    undone = _undone(es)
    project, pid = o.args["project"], o.pid
    since = o.args.get("since")
    lo = None
    if since:
        fmt = "%Y-%m-%d %H:%M" if len(since) > 10 else "%Y-%m-%d"
        lo = datetime.strptime(since, fmt).strftime("%Y-%m-%d %H:%M:%S")

    def mine(e):
        return (e.get("operation") == "restore_backup" or e.get("proj_id") == pid
                or str(pid) in (e.get("stale") or {}) or e.get("project") == project
                or project in (e.get("stale_projects") or ()))
    return [{"ts": _iso(e["ts"]), "operation": e.get("operation"), "change": e.get("summary"),
             "commit": e.get("commit"), "backup": e.get("backup"), "undone": undone(e),
             "stale": e.get("stale_projects")}
            for e in reversed(es) if mine(e) and (lo is None or e["ts"] >= lo)]


def _since_f9(o):
    """The entries recorded under the project's current last F9 that no restore undid."""
    es = _entries(o)
    undone = _undone(es)
    last = o.one("SELECT last_schedule_date FROM PROJECT WHERE proj_id = ?", o.pid)
    return [e for e in es if (e.get("stale") or {}).get(str(o.pid)) == last and not undone(e)]


def _backups(o) -> list[dict]:
    folder = os.path.join(o.work, "backups")
    stem = os.path.splitext(os.path.basename(o.db))[0].lower()
    rows = []
    for name in os.listdir(folder) if os.path.isdir(folder) else []:
        path = os.path.join(folder, name)
        if not name.lower().endswith(".db") or not os.path.isfile(path):
            continue
        m = STAMP.search(name)
        taken = (datetime.strptime(m[1], "%Y%m%d_%H%M%S") if m else datetime.fromtimestamp(os.path.getmtime(path)))
        size = os.path.getsize(path)
        rows.append({"name": name, "taken_at": taken.strftime("%Y-%m-%dT%H:%M:%S"), "kind": (m and m[2]) or "backup",
                     "size_mb": round(size / 1048576, 1), "this_db": name.lower().startswith(stem + "_")})
    rows.sort(key=lambda r: (r["taken_at"], r["name"]), reverse=True)
    return rows


def _last(o, key):
    hit = _since_f9(o)
    return hit[-1].get(key) if hit else None


SLOTS = {
    "data_date": lambda o: o.one("SELECT last_recalc_date FROM PROJECT WHERE proj_id = ?", o.pid),
    "last_f9": lambda o: o.one("SELECT last_schedule_date FROM PROJECT WHERE proj_id = ?", o.pid),
    "stale": lambda o: bool(_since_f9(o)),
    "stale_at": lambda o: _iso((_last(o, "ts") or "")[:19]) or None,
    "stale_change": lambda o: _last(o, "change"),
    "stale_writes": lambda o: len({e.get("commit") for e in _since_f9(o)}) if _since_f9(o) else None,
    "stale_entries": lambda o: len(_since_f9(o)) or None,
    "changes": lambda o: len(_project_rows(o)),
    "log_dir": lambda o: os.path.join(o.work, "editlog"),
    "backups": lambda o: len(_backups(o)),
    "backup_folder": lambda o: os.path.join(o.work, "backups"),
}
TABLES = {
    "changes": lambda o: _project_rows(o)[:CAP_LOG],
    "backups": lambda o: _backups(o)[:CAP_BACKUPS],
}
