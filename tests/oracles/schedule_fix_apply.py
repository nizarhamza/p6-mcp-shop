"""Oracles of schedule-fix-apply: P6's TASK, TASKPRED, PROJECT and CALENDAR rows read with SQL, through the network,
the transitive search and the link gaps of the schedule-quality-audit oracle (also SQL and a P6 calendar parser,
never the app's code). The dangling ends and their suggested links, the redundant links of the three categories
this skill asks for, the links that can go together (fix_ids) and the dry-run plans are recomputed here. The
golden run seeds an open finish in DEMO-SS225 (the harness setup open_finish)."""

from __future__ import annotations

from oracles import Contains
from oracles.schedule_quality_audit import (
    CATEGORIES, MILESTONES, REL, TOL_H, _dt, _gap, _lag_hpd, _mine, _net, _open, _summary, _transitive,
)

CATS = ("transitive", "duplicate", "marked_deleted")  # the categories the skill asks p6_redundant_links for
CAP_DG, CAP_RD, CAP_PLAN = 15, 15, 30


def _lag_d(o, p, s, hours) -> float:
    return round(float(hours or 0) / _lag_hpd(o, p, s), 2)


def _suggested(o, d, kind):
    """(predecessor code, successor code, type, lag days) p6_dangling proposes for an open start or finish: the
    missing half of a ladder (an FF predecessor gives an SS, an SS successor an FF, same lag), else an FS from the
    latest-finishing (to the earliest-starting open) activity of the same WBS before its start (after its finish)
    that is not linked yet; None when there is none."""
    t, _lk, by_succ, by_pred = _net(o)
    me = d["task_code"]
    if kind == "start":
        for x in sorted(by_succ.get(d["task_id"], []), key=lambda x: x["id"]):
            p = t[x["pred"]]
            if x["type"] == "PR_FF" and not _summary(p) and p["proj_id"] == o.pid:
                return (p["task_code"], me, "SS", _lag_d(o, p, d, x["lag"]))
        linked = {x["pred"] for x in by_succ.get(d["task_id"], [])}
        es = _dt(d["early_start_date"])
        c = [x for x in _mine(o) if x["wbs_id"] == d["wbs_id"] and x["task_id"] != d["task_id"] and not _summary(x)
             and x["task_id"] not in linked and es and _dt(x["early_end_date"]) and _dt(x["early_end_date"]) <= es]
        x = max(c, key=lambda x: (_dt(x["early_end_date"]), x["task_code"]), default=None)
        return x and (x["task_code"], me, "FS", 0.0)
    for x in sorted(by_pred.get(d["task_id"], []), key=lambda x: x["id"]):
        s = t[x["succ"]]
        if x["type"] == "PR_SS" and not _summary(s) and s["proj_id"] == o.pid:
            return (me, s["task_code"], "FF", _lag_d(o, d, s, x["lag"]))
    linked = {x["succ"] for x in by_pred.get(d["task_id"], [])}
    ef = _dt(d["early_end_date"])
    c = [x for x in _mine(o) if x["wbs_id"] == d["wbs_id"] and x["task_id"] != d["task_id"] and not _summary(x)
         and x["status_code"] != "TK_Complete" and x["task_id"] not in linked and ef and _dt(x["early_start_date"])
         and _dt(x["early_start_date"]) >= ef]
    x = min(c, key=lambda x: (_dt(x["early_start_date"]), x["task_code"]), default=None)
    return x and (d["task_code"], x["task_code"], "FS", 0.0)


def _dangling(o) -> list[dict]:
    t, _lk, by_succ, by_pred = _net(o)
    rows = []
    for d in sorted(_mine(o), key=lambda d: (d["task_code"], d["task_id"])):
        if not _open(d) or d["task_type"] in MILESTONES:
            continue
        for kind, lst, other, good in (("start", by_succ, "pred", ("PR_FS", "PR_SS")),
                                       ("finish", by_pred, "succ", ("PR_FS", "PR_FF"))):
            real = [x for x in lst.get(d["task_id"], []) if not _summary(t[x[other]])]
            if real and not any(x["type"] in good for x in real):
                rows.append({"kind": kind, "activity": (d["task_code"], d["task_name"]),
                             "link": _suggested(o, d, kind)})
    return sorted(rows, key=lambda r: (r["kind"] != "start", r["activity"][0]))


def _fix_items(o) -> list[tuple]:
    out = []
    for r in _dangling(o):
        if r["link"] and r["link"][:3] not in [x[:3] for x in out]:
            out.append(r["link"])
    return out


def _redundant(o) -> list[dict]:
    t, lk, _bs, _bp = _net(o)
    own = [x for x in lk if t[x["succ"]]["proj_id"] == o.pid]
    hit: dict[int, set] = {}
    for x in own:
        if any("(deleted)" in (t[x[k]]["task_name"] or "").lower() for k in ("pred", "succ")):
            hit.setdefault(x["id"], set()).add("marked_deleted")
    for i in _transitive(o):
        hit.setdefault(i, set()).add("transitive")
    seen = set()
    for x in own:
        key = (x["succ"], x["pred"], x["type"])
        if key in seen:
            hit.setdefault(x["id"], set()).add("duplicate")
        seen.add(key)
    byid = {x["id"]: x for x in own}
    rows = []
    for i, cs in hit.items():
        x = byid[i]
        p, s = t[x["pred"]], t[x["succ"]]
        g = _gap(o, x)
        rows.append({"id": i, "link": x, "pred": (p["task_code"], p["task_name"]), "succ": (s["task_code"], s["task_name"]),
                     "type": REL.get(x["type"], x["type"]), "lag": x["lag"] / _lag_hpd(o, p, s),
                     "categories": [c for c in CATEGORIES if c in cs], "drives": g is not None and abs(g) <= TOL_H})
    rows.sort(key=lambda r: (CATEGORIES.index(r["categories"][0]), r["succ"][0], r["pred"][0], r["id"]))
    return rows


def _fix_ids(o) -> list[dict]:
    """In the order listed, the links that do not drive and whose removal, with the ones kept before, leaves every
    open activity a predecessor and a successor (summary links do not count)."""
    t, _lk, by_succ, by_pred = _net(o)
    taken, out = set(), []
    for r in _redundant(o):
        x = r["link"]
        if r["drives"]:
            continue
        ok = True
        for n, lst, other in ((x["succ"], by_succ, "pred"), (x["pred"], by_pred, "succ")):
            if not _open(t[n]):
                continue
            if not [y for y in lst.get(n, []) if y["id"] not in taken and y["id"] != x["id"]
                    and not _summary(t[y[other]])]:
                ok = False
        if ok:
            taken.add(x["id"])
            out.append(r)
    return out


def _count(o, cat) -> int:
    return sum(cat in r["categories"] for r in _redundant(o))


SLOTS = {
    "data_date": lambda o: o.one("SELECT last_recalc_date FROM PROJECT WHERE proj_id = ?", o.pid),
    "last_f9": lambda o: o.one("SELECT last_schedule_date FROM PROJECT WHERE proj_id = ?", o.pid),
    "stale": lambda o: False,  # the setup changes a link type with SQL, outside the edit log of this server
    "open_starts": lambda o: sum(r["kind"] == "start" for r in _dangling(o)),
    "open_finishes": lambda o: sum(r["kind"] == "finish" for r in _dangling(o)),
    "with_suggestion": lambda o: sum(r["link"] is not None for r in _dangling(o)),
    "redundant": lambda o: len(_redundant(o)),
    "transitive": lambda o: _count(o, "transitive"),
    "duplicate": lambda o: _count(o, "duplicate"),
    "marked_deleted": lambda o: _count(o, "marked_deleted"),
    "add_error": lambda o: None if _fix_items(o) else Contains("skipped"),
    "add_refuse": lambda o: False if _fix_items(o) else None,
    "del_error": lambda o: None if _fix_ids(o) else Contains("skipped"),
    "del_refuse": lambda o: False if _fix_ids(o) else None,
    "del_open_ends": lambda o: 0 if _fix_ids(o) else None,
}

TABLES = {
    "dangling": lambda o: [{"kind": r["kind"], "activity": r["activity"],
                            **dict(zip(("pred", "succ", "type", "lag"), r["link"] or (None, None, None, None)))}
                           for r in _dangling(o)[:CAP_DG]],
    "redundant": lambda o: [{k: r[k] for k in ("pred", "succ", "type", "lag", "categories", "drives")}
                            for r in _redundant(o)[:CAP_RD]],
    "add_plan": lambda o: [{"plan": Contains(f"Add {ty} {p} -> {s}, lag {lag:g} d"), "error": None}
                           for p, s, ty, lag in _fix_items(o)[:CAP_PLAN]],
    "del_plan": lambda o: [{"plan": Contains(f"Delete {r['type']} {r['pred'][0]} -> {r['succ'][0]}"), "error": None}
                           for r in _fix_ids(o)[:CAP_PLAN]],
}
