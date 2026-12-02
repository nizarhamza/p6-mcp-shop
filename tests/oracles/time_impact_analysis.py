"""Oracles of time-impact-analysis: P6's TASK, TASKPRED, PROJECT, PROJPROP and CALENDAR rows read with SQL, and
the fragnet of the example arguments read as its own input (each add_activity and add_link edit). The fragnet is
inserted into the network of the delay-whatif oracles (new task_ids above every TASK row, the project calendar
unless one is named, lags in days of the lag rule calendar) and that small CPM (forward and backward pass on the
calendars parsed by the milestone-tracker oracles) gives every date and float after the fragnet; before is the
stored F9. The driving path walks back from the project finish along the links whose bound sets each date (the
forward pass of the schedule-risk oracles) and keeps what a fragnet activity starts, in Kahn order (the lowest
task_id first). The DCMA checks after the fragnet are the schedule-quality-audit oracles run on a temporary copy
of the database holding the fragnet and the CPM's dates. The CPM must give back the stored F9 of every open
activity; when it does not, or when the project uses a feature it does not model, every value that depends on it
is Unchecked with the reason."""

from __future__ import annotations

import heapq
import json
import os
import shutil
import sqlite3

from oracles import SUMMARY_TYPES, Contains, Oracle, Unchecked
from oracles.delay_whatif import TF_TOL_H, _finish_activity, _order, _stored, cpm, limits
from oracles.logic_date_integrity import engine
from oracles.milestone_tracker import days, dt, lag_cal, network, text
from oracles.schedule_quality_audit import _dcma
from oracles.schedule_risk import forward

MINUTE_S = 60
NEAR_DAYS = 10.0  # near_critical_days default of p6_schedule_whatif
HARD = ("CS_MSO", "CS_MEO", "CS_MSOB", "CS_MEOB", "CS_MANDSTART", "CS_MANDFIN")
MS_CAP = 15


# 4.0: the fragnet edits name the activity type (task, start_milestone, finish_milestone); results show the P6 code
TYPE_CODES = {"task": "TT_Task", "start_milestone": "TT_Mile", "finish_milestone": "TT_FinMile"}


def _code(name) -> str:
    return TYPE_CODES.get(name or "task", name)


def _edits(o) -> list:
    v = o.args["fragnet"]
    return json.loads(v) if isinstance(v, str) else v


def _prj(o, col):
    return o.one(f"SELECT {col} FROM PROJECT WHERE proj_id = ?", o.pid)


# ----------------------------------------------------------------- the network with the fragnet

def _with_fragnet(o) -> tuple[dict, list]:
    """(the network with the fragnet inserted, the fragnet task_ids in the order given)."""
    net = network(o)
    acts = net["acts"]
    cals = {r["clndr_name"]: r["clndr_id"] for r in o.sql("SELECT clndr_id, clndr_name FROM CALENDAR")}
    pcal_id = net["prj"]["clndr_id"]
    next_id = int(o.one("SELECT MAX(task_id) FROM TASK") or 0) + 1
    next_link = int(o.one("SELECT MAX(task_pred_id) FROM TASKPRED") or 0) + 1
    frag = []
    for e in _edits(o):
        if e["op"] == "add_activity":
            cid = cals[e["calendar"]] if e.get("calendar") else pcal_id
            cal = next((a["cal"] for a in acts.values() if a["clndr_id"] == cid), None) or net["pcal"]
            h = float(e.get("original_days") or 0) * cal.hpd
            a = {k: None for k in ("act_start_date", "act_end_date", "early_start_date", "early_end_date",
                                   "late_start_date", "late_end_date", "cstr_type", "cstr_date", "cstr_type2",
                                   "cstr_date2", "expect_end_date", "total_float_hr_cnt", "free_float_hr_cnt")}
            a.update(task_id=next_id, task_code=e["task_code"], task_name=e["task_name"],
                     task_type=_code(e.get("task_type")), status_code="TK_NotStart", proj_id=net["pid"],
                     clndr_id=cid, cal=cal, remain_drtn_hr_cnt=h, target_drtn_hr_cnt=h, ext=False, fragnet=True,
                     edit=e)
            acts[next_id] = a
            net["code"][e["task_code"]] = next_id
            frag.append(next_id)
            next_id += 1
        elif e["op"] == "add_link":
            p, s = net["code"][e["predecessor_code"]], net["code"][e["successor_code"]]
            lk = {"id": next_link, "pred": p, "succ": s, "type": e.get("rel_type") or "FS"}
            lk["lag"] = float(e.get("lag_days") or 0) * lag_cal(net, acts[p], acts[s]).hpd
            net["preds"].setdefault(s, []).append(lk)
            net["succs"].setdefault(p, []).append(lk)
            next_link += 1
    return net, frag


_CACHE: dict = {}


def tia(o) -> dict:
    """{net, frag, before (stored F9), after (CPM with the fragnet), fwd (res, drv of the forward pass), why}."""
    key = (o.db, o.pid, json.dumps(_edits(o), sort_keys=True), o.args.get("milestones"))
    if key not in _CACHE:
        net, frag = _with_fragnet(o)
        why = limits(net) + engine(o)["why"]
        if engine(o)["bad_open"]:
            why.append(f"the oracle CPM does not reproduce the stored F9 ({engine(o)['bad_open']} open activities differ)")
        after, fwd = {}, ({}, {})
        try:
            after = cpm(net)
            rem = {n: 0.0 if a["status_code"] == "TK_Complete" or a["task_type"] in ("TT_Mile", "TT_FinMile")
                   else float(a["remain_drtn_hr_cnt"] or 0) for n, a in net["acts"].items() if not a["ext"]}
            fwd = forward(net, _order(net), rem)
        except ValueError as e:
            why.append(f"the oracle CPM failed: {e}")
        _CACHE[key] = {"net": net, "frag": frag, "after": after, "fwd": fwd, "why": why,
                       "before": {n: _stored(a) for n, a in net["acts"].items() if not a.get("fragnet")}}
    return _CACHE[key]


def checked(fn):
    def wrapped(o):
        why = tia(o)["why"]
        return Unchecked("time-impact-analysis fragnet: " + "; ".join(why)) if why else fn(o)
    return wrapped


def _own(net):
    return [n for n, a in net["acts"].items() if not a["ext"] and a["task_type"] not in SUMMARY_TYPES]


def _kahn(net) -> dict:
    """{task_id: rank} in link order: Kahn's algorithm, the ready activity with the lowest task_id first."""
    indeg = {n: len(net["preds"].get(n, [])) for n in net["acts"]}
    ready = [n for n, k in indeg.items() if not k]
    heapq.heapify(ready)
    rank = {}
    while ready:
        n = heapq.heappop(ready)
        rank[n] = len(rank)
        for lk in net["succs"].get(n, []):
            indeg[lk["succ"]] -= 1
            if not indeg[lk["succ"]]:
                heapq.heappush(ready, lk["succ"])
    return rank


def _crit_limit(net):
    if net["prj"]["critical_path_type"] == "CT_DrivPath":
        return None
    return float(net["prj"]["critical_drtn_hr_cnt"] or 0)


def _crit(net, tf):
    lim = _crit_limit(net)
    return tf is not None and lim is not None and tf <= lim + TF_TOL_H


# ----------------------------------------------------------------- fragnet activities and impact

def _free_float(net, res, n):
    """Working hours (activity calendar) from the activity's date plus the lag to the earliest bound it gives a
    successor; None without successor."""
    a, gaps = net["acts"][n], []
    for lk in net["succs"].get(n, []):
        s = res[lk["succ"]]
        mine = res[n]["es"] if lk["type"] in ("SS", "SF") else res[n]["ef"]
        theirs = s["es"] if lk["type"] in ("FS", "SS") else s["ef"]
        lc = lag_cal(net, a, net["acts"][lk["succ"]])
        gaps.append(a["cal"].work_hours(lc.add(mine, lk["lag"]), theirs))
    return min(gaps) if gaps else None


def fragnet(o):
    t = tia(o)
    net, after = t["net"], t["after"]
    acts, rows = net["acts"], []
    for n in t["frag"]:
        a, r = acts[n], after[n]
        ff = _free_float(net, after, n)
        rows.append({"activity": (a["task_code"], a["task_name"]), "type": a["task_type"],
                     "dur": days(a["remain_drtn_hr_cnt"], a), "es": text(r["es"]), "ef": text(r["ef"]),
                     "lf": text(r["lf"]), "tf": days(r["tf"], a),
                     "ff": Unchecked("free float of a fragnet activity without successor") if ff is None else days(ff, a),
                     "critical": _crit(net, r["tf"]),
                     "preds": sorted(acts[lk["pred"]]["task_code"] for lk in net["preds"].get(n, [])),
                     "succs": sorted(acts[lk["succ"]]["task_code"] for lk in net["succs"].get(n, []))})
    return rows[:20]


def edits(o):
    out = []
    for e in _edits(o):
        if e["op"] == "add_activity":
            d = float(e.get("original_days") or 0)
            out.append({"edit": Contains("add activity", e["task_code"], _code(e.get("task_type")), f"{d:g} d")})
        else:
            lag = float(e.get("lag_days") or 0)
            out.append({"edit": Contains(f"add {e.get('rel_type') or 'FS'} {e['predecessor_code']} -> "
                                         f"{e['successor_code']}", f"lag {lag:g} d")})
    return out[:40]


def _finish(o) -> dict:
    t = tia(o)
    net = t["net"]
    before = dt(net["prj"]["scd_end_date"])
    after = max(t["after"][n]["ef"] for n in _own(net))
    pcal = net["pcal"]
    return {"before": before, "after": after, "cd": (after - before).total_seconds() / 86400,
            "wd": pcal.work_hours(before, after) / pcal.hpd, "activity": _finish_activity(net, t["after"])}


def _ms(o) -> list:
    """Every open milestone of the project (or the ones given), most delayed first: start of a start milestone,
    else finish; before = the stored F9."""
    t = tia(o)
    net, after, before = t["net"], t["after"], t["before"]
    acts, pcal = net["acts"], net["pcal"]
    given = [c.strip() for c in str(o.args.get("milestones") or "").split(",") if c.strip()]
    keys = [net["code"][c] for c in dict.fromkeys(given)] if given else \
        [n for n, a in acts.items() if not a["ext"] and not a.get("fragnet")
         and a["task_type"] in ("TT_Mile", "TT_FinMile") and a["status_code"] != "TK_Complete"]
    rows = []
    for n in keys:
        a = acts[n]
        k = "es" if a["task_type"] == "TT_Mile" else "ef"
        b, x = before[n][k], after[n][k]
        rows.append({"activity": (a["task_code"], a["task_name"]), "before": text(b), "after": text(x),
                     "delay_cd": (x - b).total_seconds() / 86400, "delay_wd": pcal.work_hours(b, x) / pcal.hpd,
                     "delayed": (x - b).total_seconds() > MINUTE_S})
    rows.sort(key=lambda r: (-round(r["delay_wd"], 2), r["after"], r["activity"][0]))
    return rows


def milestones(o):
    return [{k: r[k] for k in ("activity", "before", "after", "delay_cd", "delay_wd")} for r in _ms(o)][:MS_CAP]


# ----------------------------------------------------------------- driving path

def _path(o) -> list:
    t = tia(o)
    net, after = t["net"], t["after"]
    res, drv = t["fwd"]
    acts = net["acts"]
    end = max(after[n]["ef"] for n in _own(net))
    ends = [n for n in _own(net) if (end - after[n]["ef"]).total_seconds() <= MINUTE_S]
    ties, stack = {}, list(ends)
    while stack:
        n = stack.pop()
        if n not in ties:
            ties[n] = list(dict.fromkeys(drv.get(n, [])))
            stack.extend(ties[n])
    kids = {}
    for n, ps in ties.items():
        for p in ps:
            kids.setdefault(p, []).append(n)
    reach, stack = set(), [n for n in t["frag"] if n in ties]
    while stack:
        n = stack.pop()
        if n not in reach:
            reach.add(n)
            stack.extend(kids.get(n, ()))
    rank = _kahn(net)
    return [{"activity": (acts[n]["task_code"], acts[n]["task_name"]), "fragnet": bool(acts[n].get("fragnet")),
             "es": text(after[n]["es"]), "ef": text(after[n]["ef"]), "tf": days(after[n]["tf"], acts[n]),
             "by": [acts[p]["task_code"] for p in ties[n]], "fin": n in ends}
            for n in sorted(reach, key=lambda n: rank[n])]


def path(o):
    return _path(o)[:30]


# ----------------------------------------------------------------- existing activities

def _existing_open(net):
    return [n for n, a in net["acts"].items() if not a["ext"] and not a.get("fragnet")
            and a["status_code"] != "TK_Complete" and a["task_type"] not in SUMMARY_TYPES]


def _float_change(o) -> dict:
    t = tia(o)
    net, before, after = t["net"], t["before"], t["after"]
    acts, opn = net["acts"], _existing_open(net)
    became = sorted((n for n in opn if _crit(net, after[n]["tf"]) and not _crit(net, before[n]["tf"])),
                    key=lambda n: (round(after[n]["tf"] / acts[n]["cal"].hpd, 2), acts[n]["task_code"]))
    return {"before": sum(_crit(net, before[n]["tf"]) for n in opn),
            "after": sum(_crit(net, after[n]["tf"]) for n in opn), "became": became}


def became(o):
    t = tia(o)
    acts = t["net"]["acts"]
    return [{"activity": (acts[n]["task_code"], acts[n]["task_name"]), "tf_before": days(t["before"][n]["tf"], acts[n]),
             "tf_after": days(t["after"][n]["tf"], acts[n])} for n in _float_change(o)["became"]][:10]


def _changed(o) -> list:
    """Existing activities of the project whose early dates (a minute) or total float (3 minutes) move."""
    t = tia(o)
    acts, before, after = t["net"]["acts"], t["before"], t["after"]
    out = []
    for n, a in after.items():
        if acts[n]["ext"] or acts[n].get("fragnet"):
            continue
        b = before[n]
        moved = any(b[k] is None or abs((a[k] - b[k]).total_seconds()) > MINUTE_S for k in ("es", "ef"))
        tfm = (b["tf"] is None) != (a["tf"] is None) or (b["tf"] is not None and abs(a["tf"] - b["tf"]) > TF_TOL_H)
        if moved or tfm:
            d = acts[n]
            delta = None if b["ef"] is None else round((a["ef"] - b["ef"]).total_seconds() / 86400, 2)
            out.append({"activity": (d["task_code"], d["task_name"]), "ef_before": text(b["ef"]),
                        "ef_after": text(a["ef"]), "delta_cd": delta,
                        "tf_before": days(b["tf"], d), "tf_after": days(a["tf"], d)})
    out.sort(key=lambda r: (-abs(r["delta_cd"] or 0), r["activity"][0]))
    return out


def changed(o):
    return _changed(o)[:10]


# ----------------------------------------------------------------- assumptions

def _open_ends(o) -> list:
    t = tia(o)
    net = t["net"]
    out = []
    for n in t["frag"]:
        a = net["acts"][n]
        for side, why in (("preds", "no predecessor"), ("succs", "no successor")):
            if not net[side].get(n):
                out.append({"activity": (a["task_code"], a["task_name"]), "why": why, "edit": Contains(a["task_code"])})
    return out


def open_ends(o):
    return _open_ends(o)[:10]


def _flags(o) -> int:
    """Open ends, hard constraints of the fragnet, negative lags and SS links without lag added, and existing
    open activities that become near critical (total float within 10 days of the critical limit, critical
    neither before nor after, not near critical before)."""
    t = tia(o)
    net, before, after = t["net"], t["before"], t["after"]
    added = [e for e in _edits(o) if e["op"] == "add_link"]
    n = len(_open_ends(o)) + sum(e.get("constraint") in HARD for e in _edits(o) if e["op"] == "add_activity")
    n += sum(float(e.get("lag_days") or 0) < 0 for e in added)
    n += sum(e.get("rel_type") == "SS" and not float(e.get("lag_days") or 0) for e in added)
    lim = _crit_limit(net)
    if lim is None:
        return Unchecked("near critical under the longest path definition")
    acts = net["acts"]

    def near(tf, m):
        return tf is not None and tf <= lim + NEAR_DAYS * acts[m]["cal"].hpd + TF_TOL_H
    n += sum(near(after[m]["tf"], m) and not _crit(net, after[m]["tf"]) and not near(before[m]["tf"], m)
             and not _crit(net, before[m]["tf"]) for m in _existing_open(net))
    return n


def _failed(checks: dict):
    passes = {k: v["pass"] for k, v in checks.items() if k != "key_dates"}
    if any(isinstance(p, Unchecked) for p in passes.values()):
        return Unchecked("DCMA: the critical path test is not recomputed here")
    return [k for k, p in passes.items() if p is False]


def _after_db(o) -> str:
    """A temporary copy of the database with the fragnet rows (copied from an existing row, then set) and the
    CPM's dates and total float on every open activity of the project, and the finish on PROJECT."""
    t = tia(o)
    net, after = t["net"], t["after"]
    import tempwork  # tools/tempwork.py (tools/ is on sys.path with the golden harness)
    folder = tempwork.make("p6shop_tia_")  # removed by _dcma_after, or at exit when a failure left it open
    path = os.path.join(folder, os.path.basename(o.db))
    src = sqlite3.connect(f"file:{o.db}?mode=ro", uri=True)
    dst = sqlite3.connect(path)
    src.backup(dst)
    src.close()
    acts = net["acts"]
    some_task = next(n for n, a in acts.items() if not a["ext"] and not a.get("fragnet"))
    some_link = dst.execute("SELECT MIN(task_pred_id) FROM TASKPRED").fetchone()[0]
    wbs = dst.execute("SELECT wbs_id FROM PROJWBS WHERE proj_id = ? AND proj_node_flag = 'Y'", (net["pid"],)).fetchone()[0]
    for n in t["frag"]:
        a = acts[n]
        dst.execute("CREATE TEMP TABLE IF NOT EXISTS x AS SELECT * FROM TASK WHERE 0")
        dst.execute("DELETE FROM x")
        dst.execute("INSERT INTO x SELECT * FROM TASK WHERE task_id = ?", (some_task,))
        dst.execute("UPDATE x SET task_id = ?, task_code = ?, task_name = ?, task_type = ?, status_code = 'TK_NotStart', "
                    "wbs_id = ?, clndr_id = ?, remain_drtn_hr_cnt = ?, target_drtn_hr_cnt = ?, act_start_date = NULL, "
                    "act_end_date = NULL, cstr_type = NULL, cstr_date = NULL, cstr_type2 = NULL, cstr_date2 = NULL, "
                    "expect_end_date = NULL, phys_complete_pct = 0",
                    (n, a["task_code"], a["task_name"], a["task_type"], wbs, a["clndr_id"], a["remain_drtn_hr_cnt"],
                     a["target_drtn_hr_cnt"]))
        dst.execute("INSERT INTO TASK SELECT * FROM x")
    for lks in net["preds"].values():
        for lk in lks:
            if not (acts[lk["pred"]].get("fragnet") or acts[lk["succ"]].get("fragnet")):
                continue
            dst.execute("CREATE TEMP TABLE IF NOT EXISTS y AS SELECT * FROM TASKPRED WHERE 0")
            dst.execute("DELETE FROM y")
            dst.execute("INSERT INTO y SELECT * FROM TASKPRED WHERE task_pred_id = ?", (some_link,))
            dst.execute("UPDATE y SET task_pred_id = ?, task_id = ?, pred_task_id = ?, pred_type = ?, lag_hr_cnt = ?, "
                        "proj_id = ?, pred_proj_id = ?", (lk["id"], lk["succ"], lk["pred"], "PR_" + lk["type"],
                                                          lk["lag"], net["pid"], net["pid"]))
            dst.execute("INSERT INTO TASKPRED SELECT * FROM y")
    for n, a in acts.items():
        if a["ext"] or a["status_code"] == "TK_Complete":
            continue
        r = after[n]
        dst.execute("UPDATE TASK SET early_start_date = ?, early_end_date = ?, late_start_date = ?, late_end_date = ?, "
                    "total_float_hr_cnt = ? WHERE task_id = ?",
                    (text(r["es"]), text(r["ef"]), text(r["ls"]), text(r["lf"]), r["tf"], n))
    dst.execute("UPDATE PROJECT SET scd_end_date = ? WHERE proj_id = ?", (text(_finish(o)["after"]), net["pid"]))
    dst.commit()
    dst.close()
    return path


def _dcma_after(o):
    key = ("dcma after", o.db, json.dumps(_edits(o), sort_keys=True))
    if key not in _CACHE:
        path = _after_db(o)
        o2 = Oracle(path, o.work, o.args)
        try:
            _CACHE[key] = _failed(_dcma(o2))
        finally:
            o2.close()
            shutil.rmtree(os.path.dirname(path), ignore_errors=True)
    return _CACHE[key]


def _dcma_lists(o) -> dict:
    before, after = _failed(_dcma(o)), _dcma_after(o)
    if isinstance(before, Unchecked) or isinstance(after, Unchecked):
        u = before if isinstance(before, Unchecked) else after
        return {k: u for k in ("before", "after", "newly", "no_longer")}
    return {"before": before, "after": after, "newly": [k for k in after if k not in before],
            "no_longer": [k for k in before if k not in after]}


def _crit_definition(o):
    return Contains(f"total float <= {float(_prj(o, 'critical_drtn_hr_cnt') or 0):g} h")


def _calendar(o):
    return o.one("SELECT c.clndr_name FROM CALENDAR c JOIN PROJECT p ON p.clndr_id = c.clndr_id WHERE p.proj_id = ?",
                 o.pid)


SLOTS = {
    "data_date": lambda o: _prj(o, "last_recalc_date"),
    "last_f9": lambda o: _prj(o, "last_schedule_date"),
    "stale": lambda o: o.stale(),
    "match_rate": lambda o: round(1 - engine(o)["bad_open"] / engine(o)["open"], 4),
    "engine_trusted": lambda o: engine(o)["bad_open"] / engine(o)["open"] <= 0.01,
    "engine_mismatched": lambda o: engine(o)["bad_open"],
    "finish_before": lambda o: _prj(o, "scd_end_date"),
    "finish_after": checked(lambda o: text(_finish(o)["after"])),
    "finish_delay_cd": checked(lambda o: _finish(o)["cd"]),
    "finish_delay_wd": checked(lambda o: _finish(o)["wd"]),
    "finish_activity": checked(lambda o: tia(o)["net"]["acts"][_finish(o)["activity"]]["task_code"]),
    "impact_calendar": _calendar,
    "ms_total": checked(lambda o: len(_ms(o))),
    "ms_delayed": checked(lambda o: sum(r["delayed"] for r in _ms(o))),
    "drives_finish": checked(lambda o: bool(_path(o))),
    "path_count": checked(lambda o: len(_path(o))),
    "fc_definition": _crit_definition,
    "critical_before": lambda o: _float_change(o)["before"],
    "critical_after": checked(lambda o: _float_change(o)["after"]),
    "became_critical": checked(lambda o: len(_float_change(o)["became"])),
    "changed_total": checked(lambda o: len(_changed(o))),
    "flag_count": checked(_flags),
    "dcma_failed_before": lambda o: _failed(_dcma(o)),
    "dcma_failed_after": checked(lambda o: _dcma_lists(o)["after"]),
    "dcma_newly_failed": checked(lambda o: _dcma_lists(o)["newly"]),
    "dcma_no_longer_failed": checked(lambda o: _dcma_lists(o)["no_longer"]),
    "caveat": lambda o: Contains("the way P6 would", "crews, materials or access"),
}
TABLES = {"edits": edits, "fragnet": checked(fragnet), "milestones": checked(milestones), "path": checked(path),
          "became": checked(became), "changed": checked(changed), "open_ends": open_ends}

