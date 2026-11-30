"""Oracles of lookahead-export: P6's TASK, CALENDAR and PROJECT rows read with SQL (the window, its categories
and forecast dates as the lookahead-brief oracles work them out), the WBS bands and the grid of the documented
layout counted here, and the written workbook (the tool's output file) read back: its activity rows and WBS
bands must be the ones the SQL gives. A run with wbs= (a WBS name filter) is not modelled here: Unchecked."""

from __future__ import annotations

import os
from datetime import timedelta

from oracles import Contains, Unchecked
from oracles.lookahead_brief import _count, _crit_definition, _rows, _table, _window, weeks
from oracles.milestone_tracker import calendars, dt

AUTO_DAYS = 42  # grid auto: days up to 6 weeks, weeks beyond
SHEET = "Look-ahead"
FIRST_ROW = 7  # rows 1 to 6: title, window, legend, source and the two header rows


def _filtered(fn):
    def wrapped(o):
        return Unchecked("lookahead-export: wbs= filter not modelled") if o.args.get("wbs") else fn(o)
    return wrapped


def _grid(o) -> str:
    g = o.args.get("grid") or "auto"
    return g if g != "auto" else "day" if 7 * int(o.args["weeks"]) <= AUTO_DAYS else "week"


def _columns(o) -> list:
    """The grid columns [(from, to)]: one per calendar day the window touches (day grid), or its weeks."""
    frm, to, _days = _window(o)
    if _grid(o) == "week":
        return [(frm + timedelta(days=7 * k), min(to, frm + timedelta(days=7 * k + 7)))
                for k in range((_days + 6) // 7)]
    first = frm.replace(hour=0, minute=0, second=0, microsecond=0)
    last = (to - timedelta(microseconds=1)).date()
    return [(first + timedelta(days=k), first + timedelta(days=k + 1)) for k in range((last - first.date()).days + 1)]


def _sheet(o):
    import openpyxl
    return openpyxl.load_workbook(os.path.abspath(o.args["path"]))[SHEET]


def _written(o) -> tuple[list, list]:
    """(Activity IDs, band labels) of the workbook, top down: a column A cell that is an Activity ID of the
    project is an activity row, any other text a WBS band."""
    codes = {r["task_code"] for r in o.sql("SELECT task_code FROM TASK WHERE proj_id = ? AND delete_session_id IS NULL",
                                           o.pid)}
    ids, bands = [], []
    for (v,) in _sheet(o).iter_rows(min_row=FIRST_ROW, min_col=1, max_col=1, values_only=True):
        if v is None:
            continue
        (ids if str(v) in codes else bands).append(str(v))
    return ids, bands


def _wbs_ids(o) -> list:
    rows = _rows(o)
    wbs = {r["task_code"]: r["wbs_id"] for r in o.sql("SELECT task_code, wbs_id FROM TASK WHERE proj_id = ? AND "
                                                       "delete_session_id IS NULL", o.pid)}
    return list(dict.fromkeys(wbs[r["activity"][0]] for r in rows))


def n_acts(o):
    """Activities of the window; the workbook must hold exactly these Activity IDs (else a value that fails)."""
    want = [r["activity"][0] for r in _rows(o)]
    got = _written(o)[0]
    return len(want) if sorted(got) == sorted(want) else f"workbook IDs {got} != window {want}"


def n_bands(o):
    """WBS nodes holding listed activities; the workbook must have as many band rows."""
    want = len(_wbs_ids(o))
    got = len(_written(o)[1])
    return want if got == want else f"workbook bands {got} != {want}"


def dd_col(o):
    """The grid column holding the next work start of the project calendar from the data date: its letter
    after the fixed columns (the header labels of row 5 before the first 'Week' label)."""
    from openpyxl.utils import get_column_letter
    dd = dt(o.one("SELECT last_recalc_date FROM PROJECT WHERE proj_id = ?", o.pid))
    cal = calendars(o).get(o.one("SELECT clndr_id FROM PROJECT WHERE proj_id = ?", o.pid))
    mark = cal.next_start(dd) if cal is not None and not cal.error else dd
    head = next(_sheet(o).iter_rows(min_row=5, max_row=5, values_only=True))
    nfix = next(i for i, v in enumerate(head) if isinstance(v, str) and v.startswith("Week"))
    k = next((k for k, (a, b) in enumerate(_columns(o)) if a <= mark < b), None)
    return None if k is None else get_column_letter(nfix + 1 + k)


def warnings(o):
    out = []
    if o.stale():
        out.append(Contains("after the last F9"))
    if dd_col(o) is None:
        out.append(Contains("outside the window"))
    return [{"warning": w} for w in out]


def _file(o):
    path = os.path.abspath(o.args["path"])
    return path if os.path.isfile(path) else f"(no file at {path})"


def _project(o, col):
    return o.one(f"SELECT {col} FROM PROJECT WHERE proj_id = ?", o.pid)


FMT = "%Y-%m-%d %H:%M:%S"
SLOTS = {
    "data_date": lambda o: _project(o, "last_recalc_date"),
    "last_f9": lambda o: _project(o, "last_schedule_date"),
    "stale": lambda o: o.stale(),
    "file": _file,
    "window_from": lambda o: _window(o)[0].strftime(FMT),
    "window_to": lambda o: _window(o)[1].strftime(FMT),
    "window_days": lambda o: _window(o)[2],
    "grid_used": _grid,
    "n_acts": _filtered(n_acts),
    "n_bands": _filtered(n_bands),
    "n_cols": lambda o: len(_columns(o)),
    "dd_col": dd_col,
    "in_progress": _filtered(lambda o: _count(o, "in_progress")),
    "starting": _filtered(lambda o: _count(o, "starting")),
    "finishing": _filtered(lambda o: _count(o, "finishing")),
    "spanning": _filtered(lambda o: _count(o, "spanning")),
    "critical": _filtered(lambda o: _count(o, "critical")),
    "critical_definition": _crit_definition,
}
TABLES = {
    "weeks": weeks,
    "critical": _filtered(lambda o: _table(_rows(o, critical_only=True), 15)),
    "warnings": warnings,
}
