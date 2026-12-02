"""Oracles of portfolio-review: the projects of the EPS (the list oracle's EPS tree, P6's PROJECT and PROJWBS rows)
and, for each project, the figures of the weekly-update-review, schedule-quality-audit and progress oracles run on
that project (SQL on P6's tables and a P6 calendar parser, never the app's code): finish against the baseline and
the must finish date in working days of the project calendar, lowest float of open activities, negative float and
critical counts, % complete by units (by duration without units), SPI by units, CPI by cost, stale, DCMA grade
and failed checks. The totals and the order (latest against its baseline first, no baseline last) are worked out
here from those rows."""

from __future__ import annotations

from oracles import Contains, Oracle
from oracles import list as _list
from oracles import schedule_quality_audit as _sqa
from oracles import weekly_update_review as _wur

TOL = 1e-6


def _members(o) -> list[str]:
    """Project IDs of the EPS asked and the EPS below it (baselines and templates left out)."""
    return [r["project"][0] for r in _list._listed(o)]


def _row(o, code: str) -> dict:
    p = Oracle(o.db, o.work, {"project": code})
    finish, must = _wur._project(p, "scd_end_date"), _wur._project(p, "plan_end_date")
    bl = _wur._bl_finish(p)
    pct = _wur._pct(p)
    units = pct["units"]
    tf = _sqa._tf_days(p)
    w = _sqa._weighted(p)
    # the DCMA 14 checks that fail, in p6_health_check order (logic_density is not one of them)
    failed = [k for k, v in _sqa._dcma(p).items() if v.get("pass") is False and k not in _sqa.UNSCORED]
    return {"project": (code, _wur._project(p, "proj_short_name") and p.one(
                "SELECT wbs_name FROM PROJWBS WHERE proj_id = ? AND proj_node_flag = 'Y'", p.pid)),
            "data_date": _wur._project(p, "last_recalc_date"), "finish": finish, "bl_finish": bl,
            "variance": _wur._proj_wd(p, bl, finish), "vs_must": _wur._proj_wd(p, must, finish) if must else None,
            "min_float": min(tf, default=None), "neg": sum(_wur._is_open(t) and _wur._n(t["total_float_hr_cnt"]) < 0
                                                         and t["task_type"] not in ("TT_LOE", "TT_WBS")
                                                         for t in _wur._tasks(p)),
            "critical": _sqa._critical(p), "pct": units if units is not None else pct["duration"],
            "basis": "units" if units is not None else "duration", "spi": _wur._baseline_at_dd(p)["spi"],
            "cpi": _wur._pev_cost(p)["cpi"], "stale": p.stale(), "grade": w["grade"], "failed": failed}


def _rows(o) -> list[dict]:
    rows = [_row(o, c) for c in _members(o)]
    return sorted(rows, key=lambda r: (r["variance"] is None, -(r["variance"] or 0), r["project"][0]))


def _links(o) -> tuple[int, int]:
    """(into the list, out of it): live relationships with one end in a listed project and the other outside."""
    ids = {o.one("SELECT proj_id FROM PROJECT WHERE proj_short_name = ?", c) for c in _members(o)}
    n_in = n_out = 0
    for sp, pp in o.sql("SELECT s.proj_id, p.proj_id FROM TASKPRED r JOIN TASK s ON s.task_id = r.task_id "
                        "JOIN TASK p ON p.task_id = r.pred_task_id WHERE r.delete_session_id IS NULL "
                        "AND s.delete_session_id IS NULL AND p.delete_session_id IS NULL"):
        n_in += sp in ids and pp not in ids
        n_out += pp in ids and sp not in ids
    return n_in, n_out


def _count(o, test) -> int:
    return sum(1 for r in _rows(o) if test(r))


def _worst(o):
    rows = [r for r in _rows(o) if r["variance"] is not None]
    return max(rows, key=lambda r: r["variance"]) if rows else None


def _lowest(o):
    rows = [r for r in _rows(o) if r["min_float"] is not None]
    return min(rows, key=lambda r: r["min_float"]) if rows else None


SLOTS = {
    "projects": lambda o: len(_members(o)),
    "late_vs_baseline": lambda o: _count(o, lambda r: r["variance"] is not None and r["variance"] > TOL),
    "no_baseline": lambda o: _count(o, lambda r: r["bl_finish"] is None),
    "late_vs_must_finish": lambda o: _count(o, lambda r: r["vs_must"] is not None and r["vs_must"] > TOL),
    "negative_float": lambda o: _count(o, lambda r: r["neg"] > 0),
    "behind_spi": lambda o: _count(o, lambda r: r["spi"] is not None and r["spi"] < 1),
    "cpi_below_1": lambda o: _count(o, lambda r: r["cpi"] is not None and r["cpi"] < 1),
    "stale": lambda o: _count(o, lambda r: r["stale"]),
    "links_in": lambda o: _links(o)[0],
    "links_out": lambda o: _links(o)[1],
    "worst_project": lambda o: _worst(o) and _worst(o)["project"][0],
    "worst_wd": lambda o: _worst(o) and _worst(o)["variance"],
    "lowest_project": lambda o: _lowest(o) and _lowest(o)["project"][0],
    "lowest_float": lambda o: _lowest(o) and _lowest(o)["min_float"],
}


def projects(o):
    keys = ("project", "data_date", "finish", "bl_finish", "variance", "vs_must", "min_float", "neg", "critical", "pct",
            "basis", "spi", "cpi", "stale", "grade", "failed")
    return [{k: r[k] for k in keys} for r in _rows(o)][:25]


def notes(o):
    n = SLOTS["no_baseline"](o)
    return [{"note": Contains(f"{n} of {len(_members(o))} projects have no project baseline")}] if n else []


TABLES = {"projects": projects, "notes": notes}
