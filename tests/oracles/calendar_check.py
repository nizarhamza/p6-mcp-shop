"""Oracle of the calendar section of schedule-quality-audit and update-integrity-audit (p6_calendar_check): the
calendars a project uses read with SQL from PROJECT, TASK, TASKRSRC, RSRC and CALENDAR, their work weeks and
exceptions parsed here (the milestone-tracker calendar parser: a calendar's exceptions include its base
calendar's), and every finding worked out again from the documented rules. Not a skill module: the two skills'
oracles take SLOTS and TABLES from here."""

from __future__ import annotations

from datetime import date, datetime

from oracles import Contains
from oracles.milestone_tracker import _parse, calendars, dt

KINDS = (("calendar_missing", "error"), ("unreadable", "error"), ("base_missing", "error"),
         ("no_working_time", "error"), ("rsrc_dep_no_calendar", "error"), ("project_holiday_worked", "warning"),
         ("holiday_not_in_project", "warning"), ("no_exceptions_in_year", "warning"), ("day_hours_stale", "warning"),
         ("week_hours_stale", "info"), ("work_week_differs", "info"))
SEVERITY = {"error": 0, "warning": 1, "info": 2}
MAX_YEARS = 10
CAP = 10  # the findings table of the skills (the limit of the call)


def span(o) -> tuple[int, int, datetime, datetime]:
    """(first year, last year, start, finish): whole years from the data date (else the project start) to the
    scheduled finish (else the planned finish, else the latest activity finish), at most 10 years."""
    p = o.sql("SELECT last_recalc_date, plan_start_date, scd_end_date, plan_end_date FROM PROJECT WHERE proj_id = ?",
              o.pid)[0]
    a = dt(p["last_recalc_date"]) or dt(p["plan_start_date"])
    b = dt(p["scd_end_date"]) or dt(p["plan_end_date"]) or dt(o.one(
        "SELECT MAX(COALESCE(act_end_date, early_end_date)) FROM TASK WHERE proj_id = ? AND delete_session_id IS NULL",
        o.pid))
    y0, y1 = a.year, max(b.year, a.year)
    return y0, min(y1, y0 + MAX_YEARS - 1), a, b


def _week_hours(cal) -> list:
    return [sum(f - s for s, f in cal.week.get(wd, [])) / 60 for wd in range(7)]


def _works(cal, d: date) -> bool:
    return bool(cal.exc[d] if d in cal.exc else cal.week.get(d.weekday(), []))


def _holidays(cal, y0, y1) -> list:
    """Exception dates without working time on a weekday the work week works, in the span."""
    return sorted(d for d, sh in cal.exc.items() if y0 <= d.year <= y1 and not sh and cal.week.get(d.weekday()))


def _roles(o, raw) -> dict:
    """{clndr_id: roles}: project, activity (activities of the project), resource (resources assigned in the
    project), base (the base chain of each)."""
    roles: dict = {}

    def role(cid, r):
        roles.setdefault(cid, [])
        if r not in roles[cid]:
            roles[cid].append(r)
    pcal = o.one("SELECT clndr_id FROM PROJECT WHERE proj_id = ?", o.pid)
    if pcal is not None:
        role(pcal, "project")
    for (c,) in o.sql("SELECT clndr_id FROM TASK WHERE proj_id = ? AND delete_session_id IS NULL "
                      "AND clndr_id IS NOT NULL", o.pid):
        role(c, "activity")
    for (c,) in o.sql("SELECT r.clndr_id FROM TASKRSRC a JOIN RSRC r ON r.rsrc_id = a.rsrc_id WHERE a.proj_id = ? "
                      "AND a.delete_session_id IS NULL AND r.clndr_id IS NOT NULL", o.pid):
        role(c, "resource")
    for cid in list(roles):
        seen, b = {cid}, raw[cid]["base_clndr_id"] if cid in raw else None
        while b is not None and b not in seen and b in raw:
            role(b, "base")
            seen.add(b)
            b = raw[b]["base_clndr_id"]
    return roles


def findings(o) -> list[dict]:
    """Every finding {kind, severity, clndr_id, calendar, date, year, task_code, detail}, in the documented order:
    severity, kind, calendar, date or year, Activity ID."""
    y0, y1, _a, _b = span(o)
    raw = {r["clndr_id"]: r for r in o.sql("SELECT clndr_id, clndr_name, base_clndr_id, day_hr_cnt, week_hr_cnt, "
                                           "clndr_data FROM CALENDAR")}
    cals = calendars(o)
    roles = _roles(o, raw)
    pcal_id = o.one("SELECT clndr_id FROM PROJECT WHERE proj_id = ?", o.pid)
    out = []

    def add(kind, cid, detail, day=None, year=None, task=None):
        out.append({"kind": kind, "severity": dict(KINDS)[kind], "clndr_id": cid,
                    "calendar": raw[cid]["clndr_name"] if cid in raw else None,
                    "date": None if day is None else day.isoformat(), "year": year, "task_code": task,
                    "detail": detail})
    if o.one("SELECT COUNT(*) FROM TASK WHERE proj_id = ? AND delete_session_id IS NULL AND clndr_id IS NULL", o.pid):
        add("calendar_missing", None, Contains("have no calendar"))
    pcal = cals[pcal_id] if pcal_id in raw and not cals[pcal_id].error else None
    t0, t1 = datetime(y0, 1, 1), datetime(y1 + 1, 1, 1)
    for cid in roles:
        r = raw.get(cid)
        if r is None:
            add("calendar_missing", cid, Contains(str(cid)))
            continue
        if r["base_clndr_id"] is not None and r["base_clndr_id"] != cid and r["base_clndr_id"] not in raw:
            add("base_missing", cid, Contains(str(r["base_clndr_id"])))
        try:
            _parse(r["clndr_data"])
        except (ValueError, KeyError, IndexError):
            add("unreadable", cid, Contains("cannot be read"))
            continue
        if roles[cid] == ["base"]:
            continue  # a base calendar is checked through the calendars built on it
        cal = cals[cid]
        if cal.work_hours(t0, t1) <= 0:
            add("no_working_time", cid, Contains("No working time"))
            continue
        hours = _week_hours(cal)
        days = [h for h in hours if h]
        hpd = r["day_hr_cnt"]
        if not hpd:
            add("day_hours_stale", cid, Contains("Hours per day is empty"))
        elif days and all(abs(float(hpd) - h) > 1e-6 for h in set(days)) \
                and abs(float(hpd) - sum(hours) / len(days)) > 1e-6:
            add("day_hours_stale", cid, Contains("Hours per day is %g" % float(hpd)))
        if r["week_hr_cnt"] is not None and abs(float(r["week_hr_cnt"]) - sum(hours)) > 1e-6:
            add("week_hours_stale", cid, Contains("%g" % float(r["week_hr_cnt"])))
        for y in range(y0, y1 + 1):
            if not any(d.year == y for d in cal.exc):
                add("no_exceptions_in_year", cid, Contains(str(y)), year=y)
        if pcal is None or cid == pcal_id:
            continue
        if any(cal.week.get(wd, []) != pcal.week.get(wd, []) for wd in range(7)):
            add("work_week_differs", cid, Contains("Work week differs"))
        for d in _holidays(pcal, y0, y1):
            if _works(cal, d):
                add("project_holiday_worked", cid, Contains(d.isoformat()), day=d)
        for d in _holidays(cal, y0, y1):
            if _works(pcal, d):
                add("holiday_not_in_project", cid, Contains(d.isoformat()), day=d)
    # open resource dependent activities with an assigned resource without a usable calendar
    rd = o.sql("SELECT t.task_code, t.clndr_id AS act_clndr, a.rsrc_id, r.rsrc_id AS found, r.clndr_id FROM TASK t "
               "JOIN TASKRSRC a ON a.task_id = t.task_id AND a.delete_session_id IS NULL "
               "LEFT JOIN RSRC r ON r.rsrc_id = a.rsrc_id WHERE t.proj_id = ? AND t.delete_session_id IS NULL "
               "AND t.task_type = 'TT_Rsrc' AND t.status_code <> 'TK_Complete'", o.pid)
    bad = {}
    for x in rd:
        c = x["clndr_id"]
        if x["found"] is None or c is None or c not in raw or cals[c].error:
            bad.setdefault(x["task_code"], x["act_clndr"])
    for code, cid in bad.items():
        add("rsrc_dep_no_calendar", cid, Contains("Resource dependent"), task=code)
    rank = {k: i for i, (k, _s) in enumerate(KINDS)}
    out.sort(key=lambda f: (SEVERITY[f["severity"]], rank[f["kind"]], (f["calendar"] or "").lower(),
                            f["clndr_id"] if f["clndr_id"] is not None else -1, f["date"] or "", f["year"] or 0,
                            f["task_code"] or ""))
    return out


def _span_basis(o):
    _y0, _y1, a, b = span(o)
    return Contains(a.date().isoformat(), b.date().isoformat())


SLOTS = {
    "cal_span": _span_basis,
    "cal_found": lambda o: len(findings(o)),
}
TABLES = {
    "cal_kinds": lambda o: [{"kind": k, "n": sum(f["kind"] == k for f in findings(o))} for k, _s in KINDS],
    "cal_rows": lambda o: [{k: f[k] for k in ("kind", "calendar", "date", "detail")} for f in findings(o)][:CAP],
}
