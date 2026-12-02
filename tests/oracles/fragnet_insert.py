"""Oracles of fragnet-insert: the analysis is the time-impact-analysis oracle's (its own CPM network over P6's TASK,
TASKPRED and CALENDAR rows, never the app's code): data date, engine trust, project finish before and after, the
delays, whether the fragnet drives the finish and the fragnet activities' dates. The dry run is checked against the
fragnet the example gives: one plan line per new activity in the order given, then one per relationship (those of
each new activity as its successor, then as its predecessor), the new activities at the project's data date."""

from __future__ import annotations

from oracles import Contains
from oracles import time_impact_analysis as _tia

SHARED = ("data_date", "last_f9", "stale", "match_rate", "engine_trusted", "finish_before", "finish_after",
          "finish_delay_cd", "finish_delay_wd", "drives_finish")


def _edits(o, op: str) -> list:
    return [e for e in o.args["fragnet"] if e["op"] == op]


def fragnet(o):
    rows = _tia.TABLES["fragnet"](o)
    if not isinstance(rows, list):
        return rows
    node = o.one("SELECT wbs_short_name FROM PROJWBS WHERE proj_id = ? AND proj_node_flag = 'Y'", o.pid)
    wbs = {e["task_code"]: e.get("wbs") for e in _edits(o, "add_activity")}
    keys = ("activity", "type", "dur", "es", "ef", "tf", "preds", "succs")
    return [{**{k: r[k] for k in keys}, "wbs": wbs.get(r["activity"][0]) or node} for r in rows]


def add_plan(o):
    acts = _edits(o, "add_activity")
    new = [e["task_code"] for e in acts]
    rows = [{"line": Contains(f"Add {len(acts)} activities to {o.args['project']}")}]
    rows += [{"line": Contains(f"Add {e['task_code']} '{e['task_name']}'")} for e in acts]
    links = _edits(o, "add_link")
    order = []
    for code in new:  # a new activity's links: as successor first, then as predecessor (another new one's excepted)
        order += [x for x in links if x["successor_code"] == code and x not in order]
        order += [x for x in links if x["predecessor_code"] == code and x["successor_code"] not in new
                  and x not in order]
    for x in order:
        link = f"Add {x.get('rel_type') or 'FS'} {x['predecessor_code']} -> {x['successor_code']}"
        rows.append({"line": Contains(link, f"lag {x.get('lag_days') or 0:g} d")})
    rows.append({"line": Contains("New activities are placed at the data date")})
    return rows[:40]


SLOTS = {k: _tia.SLOTS[k] for k in SHARED}
SLOTS.update({
    "add_error": lambda o: None,
    "add_refuse": lambda o: False,
    "add_data_date": lambda o: o.one("SELECT last_recalc_date FROM PROJECT WHERE proj_id = ?", o.pid),
})
TABLES = {"fragnet": fragnet, "add_plan": add_plan, "add_reasons": lambda o: []}
