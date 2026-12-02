"""Oracles of coding-and-wbs-restructure: P6's TASK and PROJWBS rows read with SQL. The activities the rule selects
(here a WBS name: the activity's own WBS node name contains the text, case ignored), exclude left out, in Activity ID
order; the WBS codes (the node short names from the project node down, joined by the project's separator); the
plan lines of the two dry runs checked by the parts that carry data. The golden run seeds a global code type Phase
with the values ENG, BLD and TC, none assigned (the harness setup activity_codes)."""

from __future__ import annotations

from oracles import Contains

CAP_SAMPLE, CAP_PLAN = 20, 40


def _matched(o) -> list:
    text = o.args["filter"]["wbs_name_contains"].lower()
    rows = o.sql("SELECT t.task_code, t.task_name, t.wbs_id FROM TASK t JOIN PROJWBS w ON w.wbs_id = t.wbs_id WHERE "
                 "t.proj_id = ? AND t.delete_session_id IS NULL ORDER BY t.task_code, t.task_id", o.pid)
    names = {r["wbs_id"]: (r["wbs_name"] or "") for r in o.sql("SELECT wbs_id, wbs_name FROM PROJWBS WHERE proj_id = ?",
                                                                o.pid)}
    return [r for r in rows if text in names.get(r["wbs_id"], "").lower()]


def _excluded(o) -> set:
    return {x.strip() for x in (o.args.get("exclude") or "").split(",") if x.strip()}


def _chosen(o) -> list:
    return [r for r in _matched(o) if r["task_code"] not in _excluded(o)]


def _wbs_code(o, wbs_id) -> str:
    sep = o.one("SELECT name_sep_char FROM PROJECT WHERE proj_id = ?", o.pid) or "."
    node = {r["wbs_id"]: r for r in o.sql("SELECT wbs_id, parent_wbs_id, wbs_short_name, proj_node_flag FROM PROJWBS "
                                         "WHERE proj_id = ?", o.pid)}
    parts, cur = [], node[wbs_id]
    while True:
        parts.append(cur["wbs_short_name"])
        if cur["proj_node_flag"] == "Y" or cur["parent_wbs_id"] not in node:
            break
        cur = node[cur["parent_wbs_id"]]
    return sep.join(reversed(parts))


def _head(o, verb: str) -> Contains:
    n, m = len(_chosen(o)), len(_matched(o))
    return Contains(f"{verb} {n} ", o.args["project"], f"{m} activities matched, {m - n} excluded")


def codes_plan(o):
    rows = [{"line": _head(o, "Set")}]
    rows += [{"line": Contains(f"{r['task_code']} '{o.args['code_type']}'", f"-> '{o.args['code_value']}'")}
             for r in _chosen(o)]
    return rows[:CAP_PLAN]


def move_plan(o):
    rows = [{"line": _head(o, "Move")}]
    rows += [{"line": Contains(r["task_code"], f"WBS {_wbs_code(o, r['wbs_id'])} -> {o.args['wbs']}")}
             for r in _chosen(o)]
    return rows[:CAP_PLAN]


SLOTS = {
    "codes_error": lambda o: None,
    "codes_matched": lambda o: len(_matched(o)),
    "codes_excluded": lambda o: len(_matched(o)) - len(_chosen(o)),
    "codes_to_change": lambda o: len(_chosen(o)),
    "codes_refuse": lambda o: False,
    "move_error": lambda o: None,
    "move_to_change": lambda o: len(_chosen(o)),
    "move_refuse": lambda o: False,
}
TABLES = {
    "sample": lambda o: [{"activity": f"{r['task_code']} - {r['task_name']}"} for r in _chosen(o)][:CAP_SAMPLE],
    "codes_plan": codes_plan,
    "codes_reasons": lambda o: [],
    "move_plan": move_plan,
    "move_reasons": lambda o: [],
}
