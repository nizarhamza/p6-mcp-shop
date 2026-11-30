"""Oracles of calendar-review: P6's PROJECT, TASK, TASKRSRC, RSRC and CALENDAR rows read with SQL. The findings,
the span and the roles of each calendar come from the calendar check oracle (tests/oracles/calendar_check.py:
every finding worked out again from the documented rules); the calendars are parsed with the milestone-tracker
calendar parser (a calendar's exceptions include its base calendar's). The project's calendars of
p6_list_calendars are selected again with SQL: the project's own calendars, those its activities use and its
default calendar, most activities first."""

from __future__ import annotations

from oracles import Contains
from oracles.calendar_check import KINDS, _holidays, _roles, _week_hours, findings, span
from oracles.milestone_tracker import calendars

CAP_CALS, CAP_ROWS, CAP_CONTEXT = 10, 20, 10
ROLE_RANK = {"project": 0, "activity": 1, "resource": 2, "base": 3}


def _found(o) -> list:
    cache = o.__dict__.setdefault("_cr_cache", {})
    if "found" not in cache:
        cache["found"] = findings(o)
    return cache["found"]


def _raw(o) -> dict:
    return {r["clndr_id"]: r for r in o.sql("SELECT clndr_id, clndr_name, clndr_type, base_clndr_id, day_hr_cnt, "
                                           "week_hr_cnt, proj_id FROM CALENDAR")}


def t_calendars(o):
    """Every calendar the project uses (and its bases): project first, then activity, resource and base, by name."""
    raw, cals = _raw(o), calendars(o)
    roles = _roles(o, raw)
    y0, y1, _a, _b = span(o)
    acts = {r[0]: (r[1], r[2] or 0) for r in o.sql(
        "SELECT clndr_id, COUNT(*), SUM(status_code <> 'TK_Complete') FROM TASK WHERE proj_id = ? "
        "AND delete_session_id IS NULL GROUP BY clndr_id", o.pid)}
    asg = {r[0]: r[1] for r in o.sql(
        "SELECT r.clndr_id, COUNT(*) FROM TASKRSRC a JOIN TASK t ON t.task_id = a.task_id JOIN RSRC r "
        "ON r.rsrc_id = a.rsrc_id WHERE t.proj_id = ? AND a.delete_session_id IS NULL AND t.delete_session_id IS NULL "
        "GROUP BY r.clndr_id", o.pid)}
    per_cal: dict = {}
    for f in _found(o):
        per_cal[f["clndr_id"]] = per_cal.get(f["clndr_id"], 0) + 1
    out = []
    for cid in sorted(roles, key=lambda c: (ROLE_RANK[roles[c][0]], (raw[c]["clndr_name"] if c in raw else "").lower(),
                                            c)):
        r, cal = raw.get(cid), cals.get(cid)
        ok = cal is not None and not cal.error
        out.append({"name": r["clndr_name"] if r else None, "type": r["clndr_type"] if r else None,
                    "roles": roles[cid], "activities": acts.get(cid, (0, 0))[0], "open": acts.get(cid, (0, 0))[1],
                    "assignments": asg.get(cid, 0),
                    "hpd": float(r["day_hr_cnt"]) if r and r["day_hr_cnt"] else None,
                    "week": sum(_week_hours(cal)) if ok else None,
                    "holidays": len(_holidays(cal, y0, y1)) if ok else None, "findings": per_cal.get(cid, 0)})
    return out[:CAP_CALS]


def t_findings(o):
    names = {r["task_code"]: r["task_name"] for r in o.sql("SELECT task_code, task_name FROM TASK WHERE proj_id = ?",
                                                             o.pid)}
    return [{"severity": f["severity"], "kind": f["kind"], "calendar": f["calendar"], "date": f["date"],
             "year": f["year"], "activity": (f["task_code"], names.get(f["task_code"])), "detail": f["detail"]}
            for f in _found(o)][:CAP_ROWS]


def t_context(o):
    """p6_list_calendars(project=): the project's own calendars, those its activities use and its default one."""
    raw, cals = _raw(o), calendars(o)
    pdef = o.one("SELECT clndr_id FROM PROJECT WHERE proj_id = ?", o.pid)
    acts = {r[0]: r[1] for r in o.sql("SELECT clndr_id, COUNT(*) FROM TASK WHERE proj_id = ? "
                                      "AND delete_session_id IS NULL GROUP BY clndr_id", o.pid)}
    keep = [c for c, r in raw.items() if r["proj_id"] == o.pid or acts.get(c, 0) > 0 or c == pdef]
    keep.sort(key=lambda c: (-acts.get(c, 0), raw[c]["clndr_name"], c))
    out = []
    for c in keep:
        r, cal = raw[c], cals[c]
        out.append({"name": r["clndr_name"], "type": r["clndr_type"], "default": c == pdef,
                    "activities": acts.get(c, 0), "hpd": float(r["day_hr_cnt"] or 8), "week": sum(_week_hours(cal)),
                    "exceptions": len(cal.exc), "non_work": sum(1 for v in cal.exc.values() if not v)})
    return out[:CAP_CONTEXT]


def _count(kind):
    return lambda o: sum(f["kind"] == kind for f in _found(o))


def _severity(sev):
    return lambda o: sum(f["severity"] == sev for f in _found(o))


def _dd(o):
    return o.one("SELECT last_recalc_date FROM PROJECT WHERE proj_id = ?", o.pid)


SLOTS = {
    "data_date": _dd,
    "last_f9": lambda o: o.one("SELECT last_schedule_date FROM PROJECT WHERE proj_id = ?", o.pid),
    "stale": lambda o: o.stale(),
    "year_from": lambda o: span(o)[0],
    "year_to": lambda o: span(o)[1],
    "span": lambda o: Contains(span(o)[2].date().isoformat(), span(o)[3].date().isoformat()),
    "found": lambda o: len(_found(o)),
    "errors": _severity("error"),
    "warnings": _severity("warning"),
    "infos": _severity("info"),
    "holiday_worked": _count("project_holiday_worked"),
    "holiday_missing": _count("holiday_not_in_project"),
    "no_exc_year": _count("no_exceptions_in_year"),
    "day_stale": _count("day_hours_stale"),
    "week_stale": _count("week_hours_stale"),
    "week_differs": _count("work_week_differs"),
    "rsrc_dep": _count("rsrc_dep_no_calendar"),
}
TABLES = {
    "calendars": t_calendars,
    "kinds": lambda o: [{"kind": k, "n": sum(f["kind"] == k for f in _found(o))} for k, _s in KINDS],
    "findings": t_findings,
    "context": t_context,
}
