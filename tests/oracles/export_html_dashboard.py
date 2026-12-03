"""Oracles of export-html-dashboard: P6's PROJECT, PROJWBS, TASK, TASKPRED, TASKRSRC, TASKACTV, PROJCOST, CURRTYPE
and CALENDAR rows read with SQL. The progress figures use the earned value helpers of progress-earned-value (values
at the data date spread linearly over calendar time between the dates, the app's planned value definition), by the
weight of the run: units = labor and nonlabor assignment units (auto, when the project has them), cost = assignment
costs (the weight leaves expenses out; the cost figures include them); baseline rows matched to the project's
activities by Activity ID. Planned % = baseline planned at the data date / baseline budget; earned % = earned /
budget (both to 1 decimal, as the page shows them); SPI = earned / baseline planned. Dates are days (YYYY-MM-DD).
Finish variances are working days of the project calendar (the calendar parser of
milestone-tracker), later is positive. The demo raises no note (its baseline is the project baseline link, so none
is guessed, and every assignment span has working time on its calendar): the notes table is checked empty."""

from __future__ import annotations

import os

from oracles import Contains
from oracles import progress_earned_value as pe
from oracles.milestone_tracker import calendars, dt


def _project(o, pid=None):
    return o.sql("SELECT * FROM PROJECT WHERE proj_id = ?", pid or o.pid)[0]


def _cost_run(o) -> bool:
    w = o.args.get("weight") or "auto"
    if w == "cost":
        return True
    if w == "auto":  # budgeted units when the project has them, else cost
        return not pe.curves(pe.assignments(o, o.pid), pe.data_date(o))["budget"]
    return False


def _progress(o) -> dict:
    """planned %, earned % and SPI of the run's weight (units or cost)."""
    dd, bid = pe.data_date(o), pe.baseline_pid(o)

    def rows(pid):
        if _cost_run(o):  # assignment costs: the expense rows (with cost_load_type) left out
            return [r for r in pe._cost_rows(o, pid) if "cost_load_type" not in r]
        return pe.assignments(o, pid)
    cur = pe.curves(rows(o.pid), dd)
    earned, budget = cur["earned"], cur["budget"]
    pv = bl_budget = None
    if bid:
        codes = {r["task_code"] for r in o.sql("SELECT task_code FROM TASK WHERE proj_id = ? "
                                               "AND delete_session_id IS NULL", o.pid)}
        bl = pe.curves([r for r in rows(bid) if r["task_code"] in codes], pe.data_date(o, bid) or dd)
        pv, bl_budget = pe.cum(bl["planned"], dd), bl["budget"]
    return {"planned": round(100 * pv / bl_budget, 1) if bl_budget else None,
            "earned": round(100 * earned / budget, 1) if budget else None,
            "spi": earned / pv if pv else None}


def _day(v):
    return str(v)[:10] if v else None


def _finish(o, pid=None):
    """Latest finish of the project's activities (actual, else early)."""
    return o.one("SELECT MAX(COALESCE(act_end_date, early_end_date)) FROM TASK WHERE proj_id = ? "
                 "AND delete_session_id IS NULL", pid or o.pid)


def _wd(o, a, b):
    """Working days of the project calendar from a to b (b later is positive)."""
    if not (a and b):
        return None
    cal = calendars(o).get(_project(o)["clndr_id"])
    if cal is None or getattr(cal, "error", None):
        return None
    return round(cal.work_hours(dt(a), dt(b)) / cal.hpd, 2)


def _bl_finish(o):
    bid = pe.baseline_pid(o)
    return _finish(o, bid) if bid else None


def _cost(key):
    def get(o):
        c = pe.cost(o)
        return c[key] if c["available"] else None
    return get


def _file(o):
    path = os.path.abspath(o.args["path"])
    return path if os.path.isfile(path) else f"(no file at {path})"


def _code_types(o) -> int:
    return o.one("SELECT COUNT(DISTINCT c.actv_code_type_id) FROM TASKACTV a JOIN ACTVCODE c ON c.actv_code_id = "
                 "a.actv_code_id JOIN TASK t ON t.task_id = a.task_id WHERE t.proj_id = ? "
                 "AND t.delete_session_id IS NULL", o.pid)


def _warnings(o) -> list:
    return [{"warning": Contains("after its last F9")}] if o.stale() else []


SLOTS = {
    "data_date": lambda o: _project(o)["last_recalc_date"],
    "last_f9": lambda o: _project(o)["last_schedule_date"],
    "stale": lambda o: o.stale(),
    "bl_used": pe._bl_name,
    "file": _file,
    "weight_used": lambda o: Contains("cost") if _cost_run(o) else Contains("units"),
    "planned_pct": lambda o: _progress(o)["planned"],
    "earned_pct": lambda o: _progress(o)["earned"],
    "spi": lambda o: _progress(o)["spi"],
    "fc_finish": lambda o: _day(_finish(o)),
    "bl_finish": lambda o: _day(_bl_finish(o)),
    "finish_wd": lambda o: _wd(o, _bl_finish(o), _finish(o)),
    "must_finish": lambda o: _day(_project(o)["plan_end_date"]),
    "must_wd": lambda o: _wd(o, _project(o)["plan_end_date"], _finish(o)),
    "currency": _cost("currency"),
    "bac": _cost("bac"),
    "cpi": _cost("cpi"),
    "eac": _cost("eac"),
    "n_acts": lambda o: o.one("SELECT COUNT(*) FROM TASK WHERE proj_id = ? AND delete_session_id IS NULL", o.pid),
    "n_wbs": lambda o: o.one("SELECT COUNT(*) FROM PROJWBS WHERE proj_id = ? AND delete_session_id IS NULL", o.pid),
    "n_links": lambda o: o.one("SELECT COUNT(*) FROM TASKPRED r JOIN TASK t ON t.task_id = r.task_id "
                               "WHERE t.proj_id = ? AND r.delete_session_id IS NULL "
                               "AND t.delete_session_id IS NULL", o.pid),
    "n_codes": _code_types,
    "n_rsrc": lambda o: o.one("SELECT COUNT(DISTINCT rsrc_id) FROM TASKRSRC WHERE proj_id = ? "
                              "AND rsrc_id IS NOT NULL AND delete_session_id IS NULL", o.pid),
}
TABLES = {
    "notes": lambda o: [],
    "warnings": _warnings,
}
