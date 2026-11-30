"""Oracles of activity-logic-trace: P6's TASK, TASKPRED, PROJECT, PROJPROP, PROJWBS and CALENDAR rows read with
SQL. The activity's fields come from its TASK row; its links from TASKPRED (lag days on the lag calendar of the
project's schedule option); the driving predecessors are traced again from the stored early dates (gap 0) and
the chain to the float source from the stored late dates (late gap 0), with the calendar and network helpers
of the milestone-tracker and delay-whatif oracles."""

from __future__ import annotations

from oracles import Contains
from oracles.delay_whatif import _explanation, _fo_error, _late_gap, drivers, float_origin, roots
from oracles.milestone_tracker import CSTR_LABELS, TOL_H, days, lag_cal, network, text

CAP_LINKS, CAP_GAPS, CAP_CHAIN = 20, 10, 15
LAG_BASIS = {"rcal_Predecessor": "predecessor", "rcal_Successor": "successor", "rcal_24Hour": "24",
             "rcal_ProjDefault": "project"}


def _net(o):
    return network(o)


def _t0(o):
    net = _net(o)
    return net, net["code"][o.args["task_code"]]


def _act(o):
    net, n = _t0(o)
    return net["acts"][n]


def _prj(o, col):
    return o.one(f"SELECT {col} FROM PROJECT WHERE proj_id = ?", o.pid)


def _lag_d(net, lk) -> float:
    p, s = net["acts"][lk["pred"]], net["acts"][lk["succ"]]
    return lk["lag"] / lag_cal(net, p, s).hpd


def _project_of(o, a) -> str:
    return o.one("SELECT proj_short_name FROM PROJECT WHERE proj_id = ?", a["proj_id"])


def links(o, direction: str) -> list:
    """The predecessors (pred) or successors (succ) of the activity, by project, Activity ID, link type and link id."""
    net, n = _t0(o)
    own, other = ("preds", "pred") if direction == "pred" else ("succs", "succ")
    rows = []
    for lk in net[own].get(n, []):
        a = net["acts"][lk[other]]
        rows.append(((_project_of(o, a), a["task_code"], "PR_" + lk["type"], lk["id"]),
                     {"activity": (a["task_code"], a["task_name"]), "project": _project_of(o, a), "type": lk["type"],
                      "lag": _lag_d(net, lk)}))
    return [r for _k, r in sorted(rows, key=lambda x: x[0])]


def gaps(o) -> list:
    """Every successor link of the activity with its late gap (predecessor calendar), smallest first."""
    a = _act(o)
    if a["status_code"] == "TK_Complete" or a["late_end_date"] is None:
        return []
    net, n = _t0(o)
    out = []
    for lk in net["succs"].get(n, []):
        g = _late_gap(net, lk)
        s = net["acts"][lk["succ"]]
        out.append(((g, lk["id"]), {"succ": (s["task_code"], s["task_name"]), "type": lk["type"],
                                    "lag": _lag_d(net, lk), "gap": g / a["cal"].hpd}))
    return [r for _k, r in sorted(out, key=lambda x: x[0])][:CAP_GAPS]


def chain(o) -> list:
    """The activity, then every successor whose link sets the late dates (late gap 0), level by level; each row
    with its first controlling link (lowest level, then Activity ID); none at a source (the tool's
    controlled_by is empty there)."""
    a0 = _act(o)
    if a0["status_code"] == "TK_Complete" or a0["late_end_date"] is None:
        return []
    net, t0 = _t0(o)
    acts = net["acts"]
    level, order, via, i = {t0: 0}, [t0], {}, 0
    while i < len(order):
        n = order[i]
        i += 1
        ctl = [lk for lk in net["succs"].get(n, []) if abs(_late_gap(net, lk)) <= TOL_H]
        via[n] = ctl
        for lk in ctl:
            if lk["succ"] not in level:
                level[lk["succ"]] = level[n] + 1
                order.append(lk["succ"])
    rows = []
    for n in sorted(level, key=lambda m: (level[m], acts[m]["task_code"])):
        a = acts[n]
        ctl = sorted(via.get(n, []), key=lambda lk: (level.get(lk["succ"], 0), acts[lk["succ"]]["task_code"]))
        first = ctl[0] if ctl else None
        rows.append({"level": level[n], "activity": (a["task_code"], a["task_name"]), "ls": text(a["late_start_date"]),
                     "lf": text(a["late_end_date"]), "tf": days(a["total_float_hr_cnt"], a),
                     "by": _none if first is None else (acts[first["succ"]]["task_code"], acts[first["succ"]]["task_name"]),
                     "link": first and first["type"],
                     "lag": None if first is None else _lag_d(net, first)})
    return rows[:CAP_CHAIN]


def _none(value) -> bool:
    """A cell the tool leaves empty (a field missing from that row, read as null)."""
    return value is None


def _count(o, col: str) -> int:
    """Links of the activity (col task_id: its predecessors, pred_task_id: its successors), both ends alive."""
    other = "pred_task_id" if col == "task_id" else "task_id"
    return o.one(f"SELECT COUNT(*) FROM TASKPRED r JOIN TASK x ON x.task_id = r.{other} "
                 f"WHERE r.{col} = ? AND r.delete_session_id IS NULL AND x.delete_session_id IS NULL",
                 _act(o)["task_id"])


def _fo(fn):
    """A float origin value, None when p6_float_origin refuses the activity (completed, no late dates)."""
    def wrapped(o):
        a = _act(o)
        return None if a["status_code"] == "TK_Complete" or a["late_end_date"] is None else fn(o)
    return wrapped


SLOTS = {
    "data_date": lambda o: _prj(o, "last_recalc_date"),
    "last_f9": lambda o: _prj(o, "last_schedule_date"),
    "stale": lambda o: o.stale(),
    "act_name": lambda o: _act(o)["task_name"],
    "act_type": lambda o: _act(o)["task_type"],
    "act_status": lambda o: _act(o)["status_code"],
    "act_wbs": lambda o: o.one("SELECT wbs_name FROM PROJWBS WHERE wbs_id = ?", _act(o)["wbs_id"]),
    "act_calendar": lambda o: o.one("SELECT clndr_name FROM CALENDAR WHERE clndr_id = ?", _act(o)["clndr_id"]),
    "act_cstr": lambda o: CSTR_LABELS.get(_act(o)["cstr_type"]) if _act(o)["cstr_type"] else None,
    "act_cstr_date": lambda o: text(_act(o)["cstr_date"]),
    "act_actual_start": lambda o: text(_act(o)["act_start_date"]),
    "act_es": lambda o: text(_act(o)["early_start_date"]),
    "act_ef": lambda o: text(_act(o)["early_end_date"]),
    "act_ls": lambda o: text(_act(o)["late_start_date"]),
    "act_lf": lambda o: text(_act(o)["late_end_date"]),
    "act_rem_d": lambda o: days(_act(o)["remain_drtn_hr_cnt"], _act(o)),
    "act_tf": lambda o: days(_act(o)["total_float_hr_cnt"], _act(o)),
    "act_ff": lambda o: days(_act(o)["free_float_hr_cnt"], _act(o)),
    "act_longest": lambda o: _act(o)["driving_path_flag"],
    "n_pred": lambda o: _count(o, "task_id"),
    "n_succ": lambda o: _count(o, "pred_task_id"),
    "lag_basis": lambda o: Contains(LAG_BASIS.get(_net(o)["lag_rule"], "predecessor"), "calendar"),
    "fo_error": _fo_error,
    "origin_type": _fo(lambda o: float_origin(o)["type"]),
    "origin_activity": lambda o: float_origin(o)["activity"] if _fo(lambda x: True)(o) else (None, None),
    "origin_date": _fo(lambda o: float_origin(o)["date"]),
    "must_finish": _fo(lambda o: _prj(o, "plan_end_date")),
    "project_finish": _fo(lambda o: _prj(o, "scd_end_date")),
    "explanation": _fo(_explanation),
}
TABLES = {
    "preds": lambda o: links(o, "pred")[:CAP_LINKS],
    "succs": lambda o: links(o, "succ")[:CAP_LINKS],
    "drivers": drivers,
    "roots": roots,
    "gaps": gaps,
    "chain": chain,
}
