"""Golden harness of the catalog's core skills (src/<name>/): run the calls of reference/spec.json through
MCP for Primavera P6's own tools on the public demo database, resolve every slot and table, render reference/report.md.

The rendering is what the skill asks the model to write, figure for figure; the catalog build saves it as
reference/example.md and the tests compare every slot and table cell with an independent oracle
(tests/oracles). Needs a checkout of the app on PYTHONPATH with its test fixtures (tests/fixtures/make_demo.py
builds the demo database; P6MCP_SRC names the checkout when p6mcp is installed elsewhere) and its
dependencies installed. The server is pointed at a throwaway config and database: never at the user's
settings. Write tools only run as dry runs (the database file stays byte-identical). Tool messages are forced
to English (P6MCP_TOOL_LANGUAGE=en and language "en" in that config), whatever the Windows display language.

    python tools/golden.py render <name>    # print the rendering of src/<name> on the demo project
    python tools/golden.py render <name> --example 2    # the second golden run (meta.json more_examples)
    python tools/golden.py verify <name>    # render, limits, house rules and the oracles of one skill
    python tools/golden.py check            # every example.md equal to its rendering (exit 1 otherwise)

spec.json (the format is documented in docs/AUTHORING.md):
    steps   [{id, tool, args, why, optional, when}]: args (nested lists and dicts too) may hold {arg} (a skill
            argument; an empty one is left out; alone as a list item, one item per value separated by commas,
            and a list left with no item is left out) and {=step.path} (a field of an earlier result; a null
            one skips the step); optional: an error of the call is kept as {error}, its slots are null; when:
            an optional argument (default "") that must be given, else the step is skipped. An argument with
            "builds" in meta.json (a JSON value the model builds from the user's text, such as a list of edits)
            is passed as that value: "{arg}" alone, or alone as a list item (its items are added)
    slots   {name: {step, path, format, unit, none, meaning}}: path = dotted keys (and list indexes, -1 = the
            last item)
    tables  {name: {step, rows, cap, noun, empty, filter, totals, meaning, columns [{key, head, path, format,
            unit, none, in_totals}]}}: rows names a list (or a dict: one row per item, its key in _key, a
            plain value in _value); a column path "" is the row itself (lists of texts)
    checks  [{equal: ["step.path", ...], text}]
meta.json more_examples [{about, args, golden_setup}]: more golden runs (args over example_args; golden_setup
over the skill's), checked by the oracles and
not published (example.md is the first run). meta.json golden_setup (a name of SETUPS, such as seed_edit_log):
what the demo needs before each golden run of that skill; the next skill's run starts from the build again.
report.md: {slot} and {arg} placeholders, a line [table: name], blocks [if: slot] ... [end if] and
[if not: slot] ... [end if] (kept when the slot's value is true, resp. false: true, a number other than 0,
a text or list that is not empty).
"""

from __future__ import annotations

import argparse
import copy
import inspect
import json
import os
import re
import shutil
import sqlite3
import sys
from decimal import ROUND_HALF_UP, Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
SPEC_VERSION = 1
WORK_SHOWN = "C:\\P6\\demo"  # the harness work folder as example.md shows it ({work} of example_args)

FORMATS = {
    "text": "the value as returned",
    "int": "the whole number, a comma between thousands: 1,227",
    "date": "the first 10 characters: YYYY-MM-DD",
    "datetime": "the first 16 characters: YYYY-MM-DD HH:MM",
    "n0": "the number as written in the result rounded to a whole number, halves away from zero, a comma between "
          "thousands: 12,345",
    "n1": "the same to 1 decimal: 12,345.6 (-104274.95 gives -104,275.0)",
    "n2": "the same to 2 decimals: 12,345.67",
    "pct1": "the same to 1 decimal, then %: 49.7%",
    "flag": "yes for true, no for false",
    "id_name": "the two fields joined: ID - Name (the ID alone when the name is null, the none text when the ID is "
               "null)",
    "list": "the items of the list in their order, joined by a comma and a space: in_progress, finishing",
}
# unit -> what it means; the column heads of the time units end with "(<unit>)"
UNITS = {
    "wd": "working days of each activity's calendar", "wd proj": "working days of the project calendar",
    "cd": "calendar days", "d": "days of each activity's calendar (hours / hours per day)", "h": "hours",
    "qty": "resource units: hours for labor and nonlabor, the material's own unit for material",
    "cost": "cost in the database currency", "%": "percent", "count": "a count",
}
HEAD_UNITS = ("wd", "wd proj", "cd", "d", "h")
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
SLOT_RE = re.compile(r"\{([a-z][a-z0-9_]*)\}")
ARG_ONLY = re.compile(r"\{([a-z][a-z0-9_]*)\}")
REF_ONLY = re.compile(r"\{=([a-z][a-z0-9_]*)\.([A-Za-z0-9_.]+)\}")
TABLE_RE = re.compile(r"^\[table: ([a-z][a-z0-9_]*)\]$")
IF_RE = re.compile(r"^\[if( not)?: ([a-z][a-z0-9_]*)\]$")
END_IF = "[end if]"
STEPS_MARK = "[steps]"
RULES_MARK = "[rules]"  # template.md: the writing rules every core skill shares (WRITE_RULES)
# template.md of a read report skill, at most once (app 4.2.0: names p6_export_report, so min_app_version 4.2.0;
# a skill offered in the Basic profile leaves it out, that profile has no p6_export_report)
WORD_MARK = "[word]"
WORD_RULE = """Save as Word: after the report, ask once whether the user wants it as a Word document. On a yes, call
p6_export_report with markdown = the report exactly as you wrote it (every heading, line and table, no figure
changed), path = the .docx path the user gives (a remote client gives file_name instead and hands the user the
download link), project = the Project ID the report is about (left out for a report on several projects), and
prepared_by, revision, company, colors or template (a .docx or .dotx of the user's) only when the user gives
them. The tool writes the file only, never the database."""
WRITE_RULES = """Write the report:
1. Start from reference/report.md. Replace each slot placeholder (a slot name in curly braces) by the field
   named in spec.json slots (call and path), written in the slot's format (reference/fields.md). An argument
   written <name> in these instructions is the placeholder of that name in curly braces in report.md and
   checks.md: the value given (an empty optional argument is left out of the calls).
2. Replace each line [table: name] by that table: one row per item of its list, in the order returned, at
   most its cap, every cell in its column's format, the heads as in spec.json. A table with a totals entry
   ends with its Total row, taken from the totals of its call, never from adding the rows. Only a table
   built from the rows list of its call ends, when that call has more pages (next_offset not null), with
   the line "Showing the first <returned> of <total> <noun>." (returned and total of that call). A table
   built from another list or dict of the call (weeks, paths, roots, causes, counts...) ends with "Only the
   first <cap> <noun> are shown." when that list is longer than the cap, and never with a Showing line. An
   empty list gives the table's empty text; a call that failed or was skipped gives no table, and so does a
   list under a part of the result that holds only an error.
3. Keep the lines between [if: slot] and [end if] only when the slot is true (true, a number other than 0,
   a text or list that is not empty, an ID - name whose ID is not null), the lines between [if not: slot]
   and [end if] only when it is not; remove the markers.
4. Numbers: take the number as written in the result and round it, halves away from zero, to the decimals
   of its format (-104274.95 in n1 is -104,275.0); whole numbers and counts take a comma between thousands
   (1,227), also in the Showing lines. A null value is written as the slot's or column's none text, and so
   is an ID - name whose ID is null. A field that a result or a row leaves out is null (the app leaves null
   values out of its rows).
5. Never add, subtract, divide, count rows or match rows of two results: a figure that is not a slot or a
   table cell is left out. Ignore the note fields of the tools unless a slot names them.
6. Write the headings and sentences in the user's language; keep values, IDs, names and number formats
   exactly as formatted.
7. Run reference/checks.md before answering. Report a failed cross-check, never hide it; say nothing about
   the checks that pass."""
STEP_KEYS = {"id", "tool", "args", "why", "optional", "when"}
SLOT_KEYS = {"step", "path", "format", "unit", "none", "meaning"}
TABLE_KEYS = {"step", "rows", "cap", "noun", "empty", "filter", "totals", "columns", "meaning"}
COLUMN_KEYS = {"key", "head", "path", "format", "unit", "none", "in_totals"}
# never shown: the two-step write flow's token (a dry run only shows the plan); never passed: what applies it
SECRET_FIELDS = {"confirmation_token", "token_expires_in_s", "confirmation_text_required", "next"}
APPLY_ARGS = {"dry_run", "confirmation_token", "confirmation_text", "confirm"}


FULL = "_full"  # key of a step result: the same call with detail='full' (see demo().call)


class Missing(KeyError):
    """A slot or column path that the tool result does not have."""

    def __str__(self):
        return self.args[0]


class _Skip(Exception):
    """A {=step.path} argument whose value is null or missing: the step is skipped."""


_OMIT = object()  # an empty argument: the key is left out of the call


# ----------------------------------------------------------------- reading and checking a skill source

def read_text(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def load(name: str, src: str = SRC) -> dict:
    """src/<name>: {meta, template, report, checks, spec, spec_text}."""
    base = os.path.join(src, name)
    spec_text = read_text(os.path.join(base, "reference", "spec.json"))
    return {"name": name, "meta": json.loads(read_text(os.path.join(base, "meta.json"))),
            "template": read_text(os.path.join(base, "template.md")),
            "report": read_text(os.path.join(base, "reference", "report.md")),
            "checks": read_text(os.path.join(base, "reference", "checks.md")),
            "spec": json.loads(spec_text), "spec_text": spec_text}


def names(src: str = SRC) -> list[str]:
    return sorted(n for n in os.listdir(src) if os.path.isfile(os.path.join(src, n, "meta.json"))) \
        if os.path.isdir(src) else []


def _ref(text: str) -> tuple[str, str]:
    step, _, path = text.partition(".")
    return step, path


def _strings(v):
    """Every string inside an argument value (lists and dicts walked)."""
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for x in v:
            yield from _strings(x)
    elif isinstance(v, dict):
        for x in v.values():
            yield from _strings(x)


def _is_write(tool: str) -> bool:
    try:
        from p6mcp import policy
        return tool in policy.TOOL_KIND and policy.is_write(tool)
    except ImportError:
        return False


def problems(skill: dict, tool_params: dict | None = None) -> list[str]:
    """Errors of a skill source: spec shape, every name it uses defined, every slot and table used by
    report.md, units in column heads, no token of a write dry run shown. tool_params: {tool: parameter
    names} to check the step arguments."""
    spec, meta, errs = skill["spec"], skill["meta"], []
    args = {a["name"] for a in meta.get("args", [])}
    built = built_args(meta)
    if spec.get("spec") != SPEC_VERSION:
        errs.append(f"spec must be {SPEC_VERSION}")
    steps = {}
    for st in spec.get("steps", []):
        if set(st) - STEP_KEYS or not {"id", "tool", "args"} <= set(st):
            errs.append(f"step {st.get('id')!r}: keys {sorted(STEP_KEYS)} (id, tool, args required)")
            continue
        if not NAME_RE.match(st["id"]) or st["id"] in steps:
            errs.append(f"step id {st['id']!r}: lowercase name, unique")
        if tool_params is not None:
            if st["tool"] not in tool_params:
                errs.append(f"step {st['id']}: unknown tool {st['tool']}")
            else:
                errs += [f"step {st['id']}: {st['tool']} has no parameter {k!r}" for k in st["args"]
                         if k not in tool_params[st["tool"]]]
        errs += [f"step {st['id']}: {k} is never passed (write tools run as dry runs only)" for k in st["args"]
                 if k in APPLY_ARGS]
        if "when" in st and st["when"] not in optional_args(meta):
            errs.append(f"step {st['id']}: when must name an optional argument (default \"\") of the skill")
        for text in _strings(st["args"]):
            for r in REF_ONLY.finditer(text):
                if r.group(1) not in steps:
                    errs.append(f"step {st['id']}: {{={r.group(1)}...}} must name an earlier step")
            errs += [f"step {st['id']}: {{{a}}} is not an argument of the skill" for a in SLOT_RE.findall(text)
                     if a not in args]
            errs += [f"step {st['id']}: {{{a}}} builds a JSON value: write it alone, never inside a text"
                     for a in SLOT_RE.findall(text) if a in built and not ARG_ONLY.fullmatch(text)]
        steps[st["id"]] = st
    if not steps:
        errs.append("no steps")
    if meta.get("golden_setup") is not None and meta["golden_setup"] not in SETUPS:
        errs.append(f"meta.json golden_setup {meta['golden_setup']!r} is not one of {', '.join(SETUPS)}")
    for i, ex in enumerate(meta.get("more_examples") or [], 1):
        if isinstance(ex, dict) and ex.get("golden_setup") is not None and ex["golden_setup"] not in SETUPS:
            errs.append(f"meta.json more_examples {i}: golden_setup {ex['golden_setup']!r} is not one of "
                        f"{', '.join(SETUPS)}")

    def secret(where: str, step: str, path) -> list[str]:
        st = steps.get(step)
        parts = [p for x in (path if isinstance(path, list) else [path]) for p in str(x).split(".")]
        if st and _is_write(st["tool"]) and SECRET_FIELDS & set(parts):
            return [f"{where}: never show {', '.join(sorted(SECRET_FIELDS & set(parts)))} of a write dry run"]
        return []
    slots = spec.get("slots", {})
    for name, sl in slots.items():
        where = f"slot {name}"
        if not NAME_RE.match(name):
            errs.append(f"{where}: lowercase name")
        if set(sl) - SLOT_KEYS or not {"step", "path", "format", "meaning"} <= set(sl):
            errs.append(f"{where}: keys {sorted(SLOT_KEYS)} (step, path, format, meaning required)")
            continue
        if sl["step"] not in steps:
            errs.append(f"{where}: unknown step {sl['step']!r}")
        errs += _format_problems(where, sl) + secret(where, sl["step"], sl["path"])
    tables = spec.get("tables", {})
    for name, tb in tables.items():
        where = f"table {name}"
        if set(tb) - TABLE_KEYS or not {"step", "rows", "cap", "columns", "empty", "noun"} <= set(tb):
            errs.append(f"{where}: keys {sorted(TABLE_KEYS)} (step, rows, cap, noun, columns, empty required)")
            continue
        st = steps.get(tb["step"])
        if st is None:
            errs.append(f"{where}: unknown step {tb['step']!r}")
        elif tb["rows"] == "rows" and not tb.get("filter") and st["args"].get("limit") != tb["cap"]:
            errs.append(f"{where}: cap {tb['cap']} must equal the limit of step {st['id']} (one page, no counting)")
        errs += secret(where, tb["step"], tb["rows"])
        keys = set()
        for col in tb["columns"]:
            cw = f"{where} column {col.get('key')!r}"
            if set(col) - COLUMN_KEYS or not {"key", "head", "path", "format"} <= set(col):
                errs.append(f"{cw}: keys {sorted(COLUMN_KEYS)} (key, head, path, format required)")
                continue
            if col["key"] in keys or not NAME_RE.match(col["key"]):
                errs.append(f"{cw}: lowercase key, unique in the table")
            keys.add(col["key"])
            errs += _format_problems(cw, col) + secret(cw, tb["step"], col["path"])
            unit = col.get("unit")
            if unit in HEAD_UNITS and not col["head"].endswith(f"({unit})"):
                errs.append(f"{cw}: the head must end with ({unit})")
            if unit == "%" and "%" not in col["head"]:
                errs.append(f"{cw}: the head must show %")
        tot = tb.get("totals")
        if tot is not None and not (isinstance(tot, dict) and set(tot) == {"path", "label"}):
            errs.append(f"{where}: totals must be {{path, label}}")
    for chk in spec.get("checks", []):
        refs = chk.get("equal")
        if not isinstance(refs, list) or len(refs) < 2 or not chk.get("text"):
            errs.append(f"check {chk!r}: {{equal: [two step.path or more], text}}")
            continue
        errs += [f"check {chk['text']!r}: unknown step in {r!r}" for r in refs if _ref(r)[0] not in steps]
    # report.md: every placeholder defined, every slot and table used, blocks closed
    report = skill["report"]
    used = set(SLOT_RE.findall(report))
    errs += [f"report.md: {{{s}}} is not a slot or an argument" for s in sorted(used - set(slots) - args)]
    errs += [f"report.md: {{{s}}} builds a JSON value: show it through a slot of the call that echoes it"
             for s in sorted(used & set(built))]
    errs += [f"slot {s}: the name of an argument" for s in sorted(set(slots) & args)]
    lines = report.splitlines()
    tables_used, open_if = set(), None
    for i, line in enumerate(lines, 1):
        t = line.strip()
        m, c = TABLE_RE.match(t), IF_RE.match(t)
        if m:
            tables_used.add(m.group(1))
            if m.group(1) not in tables:
                errs.append(f"report.md line {i}: unknown table {m.group(1)!r}")
        elif c:
            used.add(c.group(2))
            if open_if:
                errs.append(f"report.md line {i}: [if] blocks do not nest")
            open_if = i
            if c.group(2) not in slots:
                errs.append(f"report.md line {i}: {c.group(2)!r} is not a slot")
        elif t == END_IF:
            if not open_if:
                errs.append(f"report.md line {i}: [end if] without [if]")
            open_if = None
        elif t.startswith(("[table", "[if", "[end")):
            errs.append(f"report.md line {i}: malformed marker {t!r}")
    if open_if:
        errs.append(f"report.md line {open_if}: [if] without [end if]")
    errs += [f"slot {s} is not used by report.md" for s in sorted(set(slots) - used)]
    errs += [f"table {t} is not used by report.md" for t in sorted(set(tables) - tables_used)]
    if skill["template"].count(STEPS_MARK) != 1:
        errs.append(f"template.md must hold the line {STEPS_MARK} once (the calls of spec.json go there)")
    if skill["template"].count(RULES_MARK) != 1:
        errs.append(f"template.md must hold the line {RULES_MARK} once (the writing rules every core skill shares)")
    if skill["template"].count(WORD_MARK) > 1:
        errs.append(f"template.md may hold the line {WORD_MARK} once at most (the save as Word step)")
    if "{" in SLOT_RE.sub(lambda m: "" if m.group(1) in args else m.group(0), skill["template"]):
        errs.append("template.md: a brace that is not an argument placeholder (the app leaves no field unfilled: "
                    "write 'a slot name in curly braces' instead of {slot})")
    return errs


def _format_problems(where: str, d: dict) -> list[str]:
    errs = []
    if d["format"] not in FORMATS:
        errs.append(f"{where}: format {d['format']!r} is not one of {', '.join(FORMATS)}")
    if (d["format"] == "id_name") != isinstance(d["path"], list):
        errs.append(f"{where}: id_name takes a path pair [id, name], the other formats one path")
    if d.get("unit") is not None and d["unit"] not in UNITS:
        errs.append(f"{where}: unit {d['unit']!r} is not one of {', '.join(UNITS)}")
    return errs


# ----------------------------------------------------------------- values

def get(obj, path: str):
    """Value at a dotted path (keys, list indexes, -1 = the last; "" = obj itself); Missing when there is no such
    field. A field under a null one is null (suggestion.reason when suggestion is null), and so is a field under a
    part that failed (an object holding only error: compare when p6_health_check cannot compare); a field error
    that is not there is null (the part worked)."""
    cur = obj
    parts = path.split(".") if path else []
    for i, part in enumerate(parts):
        if cur is None:
            return None
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, dict) and part == "error" and i == len(parts) - 1:
            return None
        elif isinstance(cur, dict) and set(cur) == {"error"}:
            return None
        elif isinstance(cur, list) and re.fullmatch(r"-?\d+", part) and -len(cur) <= int(part) < len(cur):
            cur = cur[int(part)]  # -1 = the last item
        else:
            raise Missing(f"no field {path!r} (missing at {part!r})")
    return cur


def truthy(value) -> bool:
    """[if: slot]: true, a number other than 0, a text or list that is not empty (null is false); an id_name
    pair is true when its ID is not null."""
    if isinstance(value, tuple):
        return value[0] is not None
    return bool(value)


def _num(v, nd: int) -> str:
    d = Decimal(str(v)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    if d == 0:
        d = abs(d)  # never -0.0
    return f"{d:,.{nd}f}"


def fmt(value, form: str, none: str = "n/a") -> str:
    """value written in the format form (FORMATS); None gives the none text."""
    if form == "id_name":
        ident, name = value if value is not None else (None, None)
        if ident is None:
            return none
        return f"{ident} - {name}" if name not in (None, "") else str(ident)
    if value is None:
        return none
    if form == "text":
        if isinstance(value, (list, dict)):
            raise ValueError(f"{value!r}: a list or dict needs the list format or a table")
        return str(value)
    if form == "int":
        if isinstance(value, bool) or float(value) != int(float(value)):
            raise ValueError(f"{value!r} is not a whole number")
        return f"{int(float(value)):,}"
    if form == "date":
        return str(value)[:10]
    if form == "datetime":
        return str(value)[:16]
    if form in ("n0", "n1", "n2"):
        return _num(value, int(form[1]))
    if form == "pct1":
        return _num(value, 1) + "%"
    if form == "flag":
        if not isinstance(value, bool):
            raise ValueError(f"{value!r} is not true or false")
        return "yes" if value else "no"
    if form == "list":
        if not isinstance(value, list):
            raise ValueError(f"{value!r} is not a list")
        return ", ".join(str(x) for x in value) if value else none
    if isinstance(value, (list, dict)):
        raise ValueError(f"{value!r}: a list or dict needs the list format or a table")
    raise ValueError(f"unknown format {form!r}")


def _cell(row, col: dict):
    """The value of a column in a row; an id_name pair keeps a part a brief row leaves out as null (Missing only when
    the row has neither part)."""
    p = col["path"]
    if not isinstance(p, list):
        return get(row, p)
    vals, missing = [], None
    for q in p:
        try:
            vals.append(get(row, q))
        except Missing as e:
            vals.append(None)
            missing = e
    if missing is not None and all(v is None for v in vals):
        raise missing
    return tuple(vals)


def numeric_args(meta: dict) -> set:
    """Arguments whose default is a whole number: written and passed as numbers (weeks=3)."""
    return {a["name"] for a in meta.get("args", []) if re.fullmatch(r"\d+", str(a.get("default") or ""))}


def built_args(meta: dict) -> dict:
    """{argument: what it builds}: arguments the model turns into a JSON value (meta.json args "builds", such as
    "the fragnet edits"): the user gives text, the call takes the value built from it."""
    return {a["name"]: a["builds"] for a in meta.get("args", []) if a.get("builds")}


def _built(val):
    """The JSON value of a built argument (None when empty; a text is read as JSON)."""
    if val in (None, ""):
        return None
    return json.loads(val) if isinstance(val, str) else copy.deepcopy(val)


def call_args(step: dict, args: dict, numeric: set = frozenset(), results: dict | None = None,
              built: dict | set = frozenset()) -> dict:
    """The step's arguments filled in, lists and dicts too: "{arg}" alone gives the argument (a number for a
    numeric argument; an empty one leaves its key out; alone as a list item, one item per value separated by
    commas: ["{updates}"] gives ["A", "B"]; a list whose items were all empty arguments leaves its key out;
    a built argument gives its JSON value, its items added when it is alone as a list item), "{=step.path}"
    alone the field of an earlier result (null, missing or an empty list: _Skip), other text has its {arg} fields replaced."""
    def fill(v):
        if isinstance(v, str):
            m = ARG_ONLY.fullmatch(v)
            if m and m.group(1) in built:
                val = _built(args.get(m.group(1)))
                return _OMIT if val is None else val
            if m:
                val = args.get(m.group(1))
                if val in (None, ""):
                    return _OMIT
                return int(val) if m.group(1) in numeric else val
            r = REF_ONLY.fullmatch(v)
            if r:
                try:
                    val = get((results or {})[r.group(1)], r.group(2))
                except (KeyError, Missing):
                    val = None
                if val is None or val == [] or (results or {}).get(r.group(1), {}).get("_failed"):
                    raise _Skip(v)  # null, missing or an empty list: nothing to pass, the call is skipped
                return val
            return SLOT_RE.sub(lambda mm: str(args.get(mm.group(1)) or ""), v)
        if isinstance(v, list):
            out = []
            for y in v:
                m = ARG_ONLY.fullmatch(y) if isinstance(y, str) else None
                if m and m.group(1) in built:  # a built value: its items (a list) or itself
                    val = _built(args.get(m.group(1)))
                    out += [] if val is None else val if isinstance(val, list) else [val]
                    continue
                if m and m.group(1) not in numeric:  # one item per value separated by commas
                    out += [p.strip() for p in str(args.get(m.group(1)) or "").split(",") if p.strip()]
                    continue
                x = fill(y)
                if x is not _OMIT:
                    out.append(x)
            return _OMIT if v and not out else out
        if isinstance(v, dict):
            return {k: x for k, x in ((k, fill(y)) for k, y in v.items()) if x is not _OMIT}
        return v
    return fill(step["args"])


def run_steps(spec: dict, args: dict, call, numeric: set = frozenset(), built: dict | set = frozenset()) -> dict:
    """{step id: tool result}; call(tool, **kwargs) runs one tool. A step whose {=step.path} argument is
    null, or whose when argument is empty, is skipped, and the ValueError of an optional step is kept: each
    gives {error, _failed: true}."""
    results = {}
    for st in spec["steps"]:
        if st.get("when") and args.get(st["when"]) in (None, ""):  # an optional call the user did not ask for
            results[st["id"]] = {"error": f"skipped: {st['when']} is empty", "_failed": True}
            continue
        try:
            kw = call_args(st, args, numeric, results, built)
        except _Skip as e:
            results[st["id"]] = {"error": f"skipped: {e.args[0]} is empty", "_failed": True}
            continue
        try:
            results[st["id"]] = call(st["tool"], **kw)
        except ValueError as e:
            if not st.get("optional"):
                raise
            results[st["id"]] = {"error": str(e), "_failed": True}
    return results


def _slot(res: dict, path):
    if isinstance(path, list):  # id_name: the pair (ID, name)
        return tuple(_slot(res, p) for p in path)
    if res.get("_failed"):
        return res["error"] if path == "error" else None
    try:
        return get(res, path)
    except Missing:
        if path == "error":
            return None
        if res.get(FULL) is not None:
            get(res[FULL], path)  # Missing there too: no such field (a mistake), else a null the brief result left out
            return None
        raise


def steps_run(spec: dict, results: dict) -> set:
    """The slots and tables of one golden run read from a real result: their step ran without failing and their
    path does not go through a part that holds only an error (compare when there is nothing to compare)."""
    out = set()
    for n, sl in spec.get("slots", {}).items():
        res = results.get(sl["step"]) or {}
        paths = sl["path"] if isinstance(sl["path"], list) else [sl["path"]]
        if sl["path"] == "error" or str(sl["path"]).endswith(".error") and not res.get("_failed") or not (
                res.get("_failed") or any(failed_part(res, p) for p in paths)):
            out.add(("slot", n))
    for n, tb in spec.get("tables", {}).items():
        res = results.get(tb["step"]) or {}
        if not (res.get("_failed") or failed_part(res, tb["rows"])):
            out.add(("table", n))
    return out


def unchecked(spec: dict, read: set) -> list[str]:
    """Strict mode (plan 7.3): the slots and tables never read from a real result in any golden run of the skill (a
    failed or skipped step, or a part holding only an error). A renamed field there would only show as n/a: add a
    more_examples run (or a golden_setup) where it works."""
    out = [f"slot {n} (step {sl['step']})" for n, sl in spec.get("slots", {}).items() if ("slot", n) not in read]
    out += [f"table {n} (step {tb['step']})" for n, tb in spec.get("tables", {}).items() if ("table", n) not in read]
    return out


def slot_values(spec: dict, results: dict) -> dict:
    return {name: _slot(results[sl["step"]], sl["path"]) for name, sl in spec.get("slots", {}).items()}


def failed_part(res, path: str) -> bool:
    """True when the list of a table sits under a part that failed (an object holding only error, such as compare
    when p6_health_check cannot compare): the table is left out, as for a failed call."""
    cur = res
    for part in path.split(".") if path else []:
        if isinstance(cur, dict) and set(cur) == {"error"}:
            return True
        if not isinstance(cur, dict) or part not in cur:
            return False
        cur = cur[part]
    return isinstance(cur, dict) and set(cur) == {"error"}


def _source(tb: dict, res: dict) -> tuple[list, bool]:
    """(rows of a table, more items than its cap in a list that is not paged)."""
    if res.get("_failed") or failed_part(res, tb["rows"]):
        return [], False
    rows = get(res, tb["rows"])
    if isinstance(rows, dict):
        rows = [dict(v, _key=k) if isinstance(v, dict) else {"_key": k, "_value": v} for k, v in rows.items()]
    if not isinstance(rows, list):
        raise Missing(f"{tb['rows']!r} is not a list or a dict")
    if tb.get("filter"):
        rows = [r for r in rows if get(r, tb["filter"])]
    return rows[:tb["cap"]], tb["rows"] != "rows" and len(rows) > tb["cap"]


def _in_full(tb: dict, res: dict, col: dict) -> bool:
    """A column that no row of a brief result has, but a row of the same call with detail='full' has: null in every
    row (the brief rows left it out), not a mistake."""
    full = res.get(FULL)
    if full is None:
        return False
    try:
        rows = _source(tb, full)[0]
    except Missing:
        return False
    for r in rows:
        try:
            _cell(r, col)
            return True
        except Missing:
            continue
    return False


def table_rows(spec: dict, results: dict) -> dict:
    """{table: [{key: raw value}]}, the totals row last (key '_label' holds its label)."""
    out = {}
    for name, tb in spec.get("tables", {}).items():
        res = results[tb["step"]]
        try:
            src = _source(tb, res)[0]
        except Missing as e:
            raise Missing(f"table {name}: {e}") from None
        rows = [{} for _ in src]
        for c in tb["columns"]:  # a field some rows lack is null there; one no row has is a mistake
            found, missing = False, None
            for row, r in zip(rows, src, strict=True):
                try:
                    row[c["key"]] = _cell(r, c)
                    found = True
                except Missing as e:
                    row[c["key"]], missing = None, e
            if missing is not None and not found and not _in_full(tb, res, c):
                raise Missing(f"table {name}: {missing}")
        if rows and tb.get("totals"):
            tot = get(res, tb["totals"]["path"])
            first = tb["columns"][0]["key"]
            rows.append({"_label": tb["totals"]["label"],
                         **{c["key"]: _cell(tot, c) for c in tb["columns"] if c["key"] != first
                            and c.get("in_totals", True)}})
        out[name] = rows
    return out


def check_results(spec: dict, results: dict) -> list[str]:
    """The spec's cross-checks that fail on these results (a failed optional step is not checked)."""
    errs = []
    for chk in spec.get("checks", []):
        refs = [_ref(r) for r in chk["equal"]]
        if any(results[s].get("_failed") for s, _p in refs):
            continue
        vals = [_slot(results[s], p) for s, p in refs]
        if any(v != vals[0] for v in vals[1:]):
            pairs = ", ".join(f"{r}={v!r}" for r, v in zip(chk["equal"], vals, strict=True))
            errs.append(f"check failed: {chk['text']} ({pairs})")
    return errs


# ----------------------------------------------------------------- rendering

def render_table(tb: dict, rows: list[dict], res: dict, overflow: bool = False) -> list[str]:
    if res.get("_failed") or failed_part(res, tb["rows"]):
        return []  # the call (or the part of it) failed, or was skipped: an [if: ...error] block says why
    if not rows:
        return [tb["empty"]]
    cols = tb["columns"]
    out = ["| " + " | ".join(c["head"] for c in cols) + " |", "|" + "|".join("-" for _ in cols) + "|"]
    for r in rows:
        if "_label" in r:
            cells = [r["_label"]] + [fmt(r[c["key"]], c["format"], c.get("none", "n/a")) if c["key"] in r else ""
                                     for c in cols[1:]]
        else:
            cells = [fmt(r[c["key"]], c["format"], c.get("none", "n/a")) for c in cols]
        out.append("| " + " | ".join(x.replace("|", "/") for x in cells) + " |")
    if tb["rows"] == "rows" and res.get("next_offset") is not None:
        out += ["", f"Showing the first {res['returned']:,} of {res['total']:,} {tb['noun']}."]
    elif overflow:
        out += ["", f"Only the first {tb['cap']:,} {tb['noun']} are shown."]
    return out


def render(skill: dict, results: dict, args: dict) -> str:
    """report.md with every slot, argument, table and [if] block resolved (a missing field raises Missing)."""
    spec = skill["spec"]
    raw = slot_values(spec, results)
    slots = spec.get("slots", {})

    def put(m):
        name = m.group(1)
        if name in slots:
            return fmt(raw[name], slots[name]["format"], slots[name].get("none", "n/a"))
        return str(args.get(name) or "")
    rows = table_rows(spec, results)
    out, keep = [], True
    for line in skill["report"].splitlines():
        t = line.strip()
        m, c = TABLE_RE.match(t), IF_RE.match(t)
        if c:
            keep = truthy(raw[c.group(2)]) != bool(c.group(1))
            continue
        if t == END_IF:
            keep = True
            continue
        if not keep:
            continue
        if m:
            tb = spec["tables"][m.group(1)]
            res = results[tb["step"]]
            out += render_table(tb, rows[m.group(1)], res, _source(tb, res)[1])
            continue
        out.append(SLOT_RE.sub(put, line))
    text = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def _lit(v, numeric: set, built: dict | None = None) -> str:
    """An argument value as the call list writes it (JSON, a numeric {arg} without quotes, a built argument as
    <what it builds>)."""
    built = built or {}
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "null"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        m = ARG_ONLY.fullmatch(v)
        r = REF_ONLY.fullmatch(v)
        if r:
            return f"<{r.group(1)}.{r.group(2)}>"  # a field of an earlier result (no brace: the app fills every field)
        if m and m.group(1) in built:
            return f"<{built[m.group(1)]}>"
        return v if m and m.group(1) in numeric else json.dumps(v)
    if isinstance(v, list):
        return "[" + ", ".join(_lit(x, numeric, built) for x in v) + "]"
    return "{" + ", ".join(f"{json.dumps(k)}: {_lit(x, numeric, built)}" for k, x in v.items()) + "}"


def steps_text(spec: dict, numeric: set = frozenset(), optional: set = frozenset(), built: dict | None = None) -> str:
    """The numbered calls of spec.json for template.md ([steps]): p6_tool(name="{arg}", limit=15), with
    what to do for an optional call, a {=step.path} argument, a built argument and an empty argument."""
    lines, empty, built = [], set(), built or {}
    for i, st in enumerate(spec["steps"], 1):
        parts = [f"{k}={_lit(v, numeric, built)}" for k, v in st["args"].items()]
        why = f": {st['why']}" if st.get("why") else ""
        line = f"{i}. {st['id']} = {st['tool']}({', '.join(parts)}){why}"
        refs = sorted({(m.group(1), m.group(2)) for s in _strings(st["args"]) for m in REF_ONLY.finditer(s)})
        for step, path in refs:
            line += (f". <{step}.{path}> is the field {path} of the result of {step}: when it is null, missing or "
                     "an empty list, skip this call (its fields are null)")
        for name in sorted({a for s in _strings(st["args"]) for a in SLOT_RE.findall(s) if a in built}):
            line += (f". <{built[name]}> is a JSON value you build from the argument {name} as this skill says "
                     "(never its text)")
        for k, v in st["args"].items():
            items = sorted({m.group(1) for y in v if isinstance(y, str) for m in [ARG_ONLY.fullmatch(y)]
                            if m and m.group(1) not in numeric and m.group(1) not in built}) \
                if isinstance(v, list) else []
            if items:
                line += (f". In {k}=[...], write one list item per value of the argument {' and '.join(items)} "
                         f"(values separated by commas: \"A,B\" gives \"A\", \"B\"); leave {k} out when it is empty")
        if st.get("when"):
            line += (f". Make this call only when <{st['when']}> is given; when it is empty, skip it (its fields are "
                     "null)")
        if st.get("optional"):
            line += f". If this call returns an error, keep its message as {st['id']}.error (its other fields are null)"
        lines.append(line + ("" if line.endswith(".") else "."))
        empty |= {a for s in _strings(st["args"]) for a in SLOT_RE.findall(s) if a in optional}
    if empty:
        lines.append(f"Leave out an argument whose value is empty ({', '.join(sorted(empty))}).")
    return "\n".join(lines)


def optional_args(meta: dict) -> set:
    """Arguments that may be empty (default ""): left out of the calls when empty."""
    return {a["name"] for a in meta.get("args", []) if a.get("default") == ""}


def fields_md(skill: dict) -> str:
    """reference/fields.md: what every slot and table column is, from spec.json."""
    spec, meta = skill["spec"], skill["meta"]
    out = [f"# Fields of {meta['title']}", "",
           ("Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied "
            "from one field of one call; write it in its format, never compute it."), "", "## Calls", "",
           steps_text(spec, numeric_args(meta), optional_args(meta), built_args(meta)), "", "## Formats", ""]
    forms = {d.get("format") for d in spec.get("slots", {}).values()} | {
        c.get("format") for tb in spec.get("tables", {}).values() for c in tb["columns"]}
    out += [f"- {k}: {v}" for k, v in FORMATS.items() if k in forms]  # only the formats this skill uses
    out += ["- A null value is written as the slot's or column's none text (n/a unless stated).",
            "- [if: slot] is true for true, a number other than 0, a text or list that is not empty.", "",
            "## Arguments", ""]
    out += [f"- {{{a['name']}}}: {a['description']}, as given" + (f"; the calls take <{a['builds']}> built from it"
                                                                  if a.get("builds") else "")
            for a in meta.get("args", [])]
    out += ["", "## Units", ""]
    used = {d.get("unit") for d in spec.get("slots", {}).values()} | {
        c.get("unit") for tb in spec.get("tables", {}).values() for c in tb["columns"]}
    out += [f"- {k}: {v}" for k, v in UNITS.items() if k in used]
    out += ["", "## Slots", "", "| Slot | Field (call.path) | Unit | Format | None | Meaning |", "|-|-|-|-|-|-|"]
    for name, sl in spec.get("slots", {}).items():
        out.append(f"| {name} | {sl['step']}.{sl['path']} | {sl.get('unit') or ''} | {sl['format']} | "
                   f"{sl.get('none', 'n/a')} | {sl['meaning']} |")
    for name, tb in spec.get("tables", {}).items():
        out += ["", f"## Table {name}", ""]
        if tb.get("meaning"):
            out += [tb["meaning"], ""]
        src = f"{tb['step']}.{tb['rows']}"
        line = f"Rows: {src}, in the order returned, at most {tb['cap']}"
        if any(c["path"] in ("_key", "_value") for c in tb["columns"]):
            line += " (a dict gives one row per item: its key is _key, a plain value _value)"
        if tb.get("filter"):
            line += f", only the rows whose {tb['filter']} is true"
        out.append(line + ".")
        if tb.get("totals"):
            out.append(f"Last row: {tb['totals']['label']!r} in the first column, the other columns from "
                       f"{tb['step']}.{tb['totals']['path']} (same field names; blank where marked).")
        if tb["rows"] == "rows":
            out.append(f"When {tb['step']}.next_offset is not null, add the line: Showing the first <returned> of "
                       f"<total> {tb['noun']}. (returned and total of {tb['step']}).")
        else:
            out.append(f"When the list holds more than {tb['cap']} items, add the line: Only the first {tb['cap']} "
                       f"{tb['noun']} are shown.")
        out.append(f"No rows: write {tb['empty']!r} instead of the table (nothing when the call failed).")
        out += ["", "| Column | Field (row path) | Unit | Format | None | In totals row |", "|-|-|-|-|-|-|"]
        for c in tb["columns"]:
            p = " + ".join(c["path"]) if isinstance(c["path"], list) else (c["path"] or "(the row itself)")
            tot = "" if not tb.get("totals") else ("label" if c is tb["columns"][0] else
                                                   "yes" if c.get("in_totals", True) else "blank")
            none = c.get("none", "n/a")
            out.append(f"| {c['head']} | {p} | {c.get('unit') or ''} | {c['format']} | {none} | {tot} |")
    if spec.get("checks"):
        out += ["", "## Cross-checks (equal values)", ""]
        out += [f"- {chk['text']}: {' = '.join(chk['equal'])}" for chk in spec["checks"]]
    return "\n".join(out) + "\n"


# ----------------------------------------------------------------- the demo database and the server

_DEMO: dict = {}
# Since 3.7.0 the app writes the notes, caveats, warnings and explanations of its tools in the language of its
# Language setting (auto = the Windows display language): the harness renders the English text on any Windows.
LANGUAGE, LANGUAGE_ENV = "en", "P6MCP_TOOL_LANGUAGE"


def force_english(s) -> None:
    """Tool messages in English: P6MCP_TOOL_LANGUAGE=en (it overrides the setting) and language "en" in the
    throwaway config of the demo server; RuntimeError when the app still answers in another language. An app
    before 3.7.0 has no Language setting for its tools: nothing to do."""
    os.environ[LANGUAGE_ENV] = LANGUAGE
    try:
        from p6mcp import config, messages
    except ImportError:
        return
    path = os.environ.get("P6MCP_CONFIG")
    if not path:  # make_demo.server() always sets it: never touch the user's settings
        raise RuntimeError("P6MCP_CONFIG is not set: refusing to write the user's settings")
    data = config.read_file(path)[0] or {}
    if data.get("language") != LANGUAGE:
        config.save(dict(data, language=LANGUAGE), path)
        refresh = getattr(s, "_refresh", None)
        if refresh is not None:
            refresh()
    got = messages.language()
    if got != LANGUAGE:
        raise RuntimeError(f"the app answers in {got!r}, not {LANGUAGE!r}: the example reports must be English")


def p6mcp_src() -> str:
    """The app checkout that holds tests/fixtures/make_demo.py."""
    env = os.environ.get("P6MCP_SRC")
    if env:
        return os.path.abspath(env)
    import p6mcp
    return os.path.dirname(os.path.dirname(os.path.abspath(p6mcp.__file__)))


def demo() -> dict:
    """{server, db, work, call, params, keep}: the demo database (built once per process in a temp folder removed
    at interpreter exit: demo.db and the two demo XER files) and the server pointed at it (writes allowed: dry runs)."""
    if _DEMO:
        return _DEMO
    fixtures = os.path.join(p6mcp_src(), "tests", "fixtures")
    if not os.path.isfile(os.path.join(fixtures, "make_demo.py")):
        raise RuntimeError(f"no tests/fixtures/make_demo.py in the app checkout {p6mcp_src()}: put a checkout "
                           "of nizarhamza/p6-mcp with its tests on PYTHONPATH, or set P6MCP_SRC")
    sys.path.insert(0, fixtures)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    os.environ[LANGUAGE_ENV] = LANGUAGE  # before the server is imported and before any call
    import make_demo
    import tempwork
    work = tempwork.make("p6shop_golden_")  # removed at exit, the server's connections closed first
    if "p6mcp.server" not in sys.modules and not os.environ.get("P6MCP_CONFIG"):
        # make_demo's throwaway config, in work (removed with it) but in a subfolder: reset_outputs removes the files
        os.makedirs(os.path.join(work, "config"))
        os.environ["P6MCP_CONFIG"] = os.path.join(work, "config", "config.json")
    db = os.path.join(work, "demo.db")
    info = make_demo.build_db(db, work)
    s = make_demo.server()
    force_english(s)

    params = {t: set(inspect.signature(f).parameters) for t, f in s.REGISTERED.items()}

    def call(tool: str, **kw):
        res = s.REGISTERED[tool](**kw)
        if "detail" in params.get(tool, ()) and "detail" not in kw and isinstance(res, dict):
            res = dict(res)  # 4.0 rows are brief by default: keep the full shape to tell a null from a mistake
            res[FULL] = s.REGISTERED[tool](**kw, detail="full")
        return res
    keep = {os.path.basename(p) for p in (db, info[make_demo.PROJ], info[make_demo.PROJ_BL])}
    _DEMO.update(server=s, db=db, work=work, call=call, params=params, info=info, make_demo=make_demo, keep=keep,
                 log=_log_files(work), backups=sorted(_backup_names(work)), renamed={})
    return _DEMO


def _log_dir(work: str) -> str:
    return os.path.join(work, "editlog")


def _log_files(work: str) -> dict:
    """{file name: content} of the edit log files (edits_YYYYMMDD.jsonl) in the work folder."""
    folder, out = _log_dir(work), {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if re.fullmatch(r"edits_\d{8}\.jsonl", name):
            with open(os.path.join(folder, name), "rb") as fh:
                out[name] = fh.read()
    return out


def _backup_names(work: str) -> list[str]:
    folder = os.path.join(work, "backups")
    return [n for n in os.listdir(folder) if n.lower().endswith(".db")] if os.path.isdir(folder) else []


def _forget_log_cache() -> None:
    """The server caches the edit log files by time and size: read them again after the harness rewrote them."""
    try:
        from p6mcp.core.state import _log_cache
    except ImportError:
        return
    _log_cache.clear()


def _restore_log_and_backups() -> None:
    """The edit log and the backup names as build_db left them (a setup may have changed them)."""
    d = demo()
    folder = os.path.join(d["work"], "backups")
    for new, old in d["renamed"].items():
        if os.path.isfile(os.path.join(folder, new)):
            os.rename(os.path.join(folder, new), os.path.join(folder, old))
    d["renamed"].clear()
    if _log_files(d["work"]) != d["log"]:
        log = _log_dir(d["work"])
        for name in _log_files(d["work"]):
            os.remove(os.path.join(log, name))
        os.makedirs(log, exist_ok=True)
        for name, data in d["log"].items():
            with open(os.path.join(log, name), "wb") as fh:
                fh.write(data)
        _forget_log_cache()


# The stamp the build's backups take for a setup that shows them (their names carry the clock time of the run).
BACKUP_STAMP = "20261026_180000"


def _setup_seed_edit_log() -> None:
    """Edit log of two confirmed writes on DEMO-SS225 (make_demo.seed_edit_log: a remaining duration raised by
    2 days, then a relationship added; the project reads as stale from then on) instead of the build's import
    entries, and the build's backups under a fixed stamp: both carry the clock time of the run, which a
    rendering must not show. Only the log and the backup names change, never the database."""
    d = demo()
    log = _log_dir(d["work"])
    for name in _log_files(d["work"]):
        os.remove(os.path.join(log, name))
    _forget_log_cache()
    folder = os.path.join(d["work"], "backups")
    old = sorted(_backup_names(d["work"]), key=lambda n: (os.path.getmtime(os.path.join(folder, n)), len(n), n))
    for i, name in enumerate(old):
        stem = os.path.splitext(os.path.basename(d["db"]))[0]
        new = f"{stem}_{BACKUP_STAMP}" + (f"_{i + 1}" if i else "") + ".db"
        os.rename(os.path.join(folder, name), os.path.join(folder, new))
        d["renamed"][new] = name
    d["make_demo"].seed_edit_log()


OPEN_FINISH_SQL = ("SELECT t.task_id FROM TASK t JOIN TASKPRED r ON r.pred_task_id = t.task_id JOIN PROJECT p ON "
                   "p.proj_id = t.proj_id WHERE p.proj_short_name = 'DEMO-SS225' AND t.status_code = 'TK_NotStart' AND "
                   "t.task_type = 'TT_Task' GROUP BY t.task_id HAVING COUNT(*) = 1 ORDER BY t.task_code LIMIT 1")


def _setup_open_finish() -> None:
    """A dangling end in DEMO-SS225: the only successor link (FS) of the first not started task with one successor
    turned SS, so its finish drives nothing (p6_dangling suggests the matching FF of a ladder). The database is
    changed: a copy is kept and the next reset_outputs puts it back."""
    d = demo()
    shutil.copyfile(d["db"], d["db"] + ".orig")
    d["db_changed"] = True
    con = sqlite3.connect(d["db"])
    try:
        tid = con.execute(OPEN_FINISH_SQL).fetchone()[0]
        con.execute("UPDATE TASKPRED SET pred_type = 'PR_SS' WHERE pred_task_id = ?", (tid,))
        con.commit()
    finally:
        con.close()


# A global activity code type of the demo for the coding-and-wbs-restructure skill (make_demo has none)
CODE_TYPE = (900, "Phase", "AS_Global")
CODE_VALUES = ((901, "ENG", "Engineering"), (902, "BLD", "Building"), (903, "TC", "Testing and commissioning"))


def _setup_activity_codes() -> None:
    """A global activity code type Phase with three values (ENG, BLD, TC) in the demo, none assigned yet: the
    coding-and-wbs-restructure skill assigns one. The database is changed: a copy is kept and the next
    reset_outputs puts it back."""
    d = demo()
    shutil.copyfile(d["db"], d["db"] + ".orig")
    d["db_changed"] = True
    con = sqlite3.connect(d["db"])
    try:
        con.execute("INSERT INTO ACTVTYPE (actv_code_type_id, seq_num, actv_code_type, proj_id, actv_code_type_scope) "
                    "VALUES (?, 1, ?, NULL, ?)", CODE_TYPE)
        for i, (cid, short, name) in enumerate(CODE_VALUES):
            con.execute("INSERT INTO ACTVCODE (actv_code_id, parent_actv_code_id, actv_code_type_id, actv_code_name, "
                        "short_name, seq_num) VALUES (?, NULL, ?, ?, ?, ?)", (cid, CODE_TYPE[0], name, short, i + 1))
        con.commit()
    finally:
        con.close()


# An activity added to DEMO-SS225 only (missing from DEMO-SS225_PREV), started before the previous data date and
# carrying a constraint, for update-integrity-audit (added_in_progress and constraints_changed, new_activity)
ADDED_CODE = ("CON-CIV-9010", "Unforeseen duct repair (added in progress)", "CS_MSOA", "2026-10-12 08:00:00")
ADDED_FROM_SQL = ("SELECT t.task_id FROM TASK t JOIN PROJECT p ON p.proj_id = t.proj_id WHERE p.proj_short_name = "
                  "'DEMO-SS225' AND t.status_code = 'TK_Active' AND t.task_type = 'TT_Task' AND t.act_start_date < "
                  "'2026-10-19' ORDER BY t.task_code LIMIT 1")


def _setup_added_in_progress() -> None:
    """A copy of the first in progress task of DEMO-SS225 started before 2026-10-19 (the data date of DEMO-SS225_PREV)
    under a new Activity ID and name, with no link and a start on or after constraint: an activity the previous update
    did not show. The database is changed: a copy is kept and the next reset_outputs puts it back."""
    d = demo()
    shutil.copyfile(d["db"], d["db"] + ".orig")
    d["db_changed"] = True
    con = sqlite3.connect(d["db"])
    try:
        src = con.execute(ADDED_FROM_SQL).fetchone()[0]
        cols = [r[1] for r in con.execute("PRAGMA table_info(TASK)")]
        new_id = con.execute("SELECT MAX(task_id) + 1 FROM TASK").fetchone()[0]
        code, name, cstr, when = ADDED_CODE
        vals = {"task_id": new_id, "task_code": code, "task_name": name, "cstr_type": cstr, "cstr_date": when,
                "guid": None}
        pick = ", ".join("?" if c in vals else c for c in cols)
        args = [vals[c] for c in cols if c in vals]
        con.execute(f"INSERT INTO TASK ({', '.join(cols)}) SELECT {pick} FROM TASK WHERE task_id = ?", (*args, src))
        con.commit()
    finally:
        con.close()


def _setup_previous_audit() -> None:
    """An earlier health check of DEMO-SS225 saved as a snapshot (a full p6_health_check run): the audit then
    compares with it (p6_health_check compare_with="previous"). reset_outputs removes it before the next run."""
    demo()["call"]("p6_health_check", project="DEMO-SS225")


# meta.json "golden_setup": what the demo needs before that skill's golden runs (only for that skill: the next
# run's reset_outputs puts the demo back as build_db left it)
SETUPS = {"seed_edit_log": _setup_seed_edit_log, "open_finish": _setup_open_finish,
          "previous_audit": _setup_previous_audit, "activity_codes": _setup_activity_codes,
          "added_in_progress": _setup_added_in_progress}


def reset_outputs() -> None:
    """Before each golden run: no health snapshot and no output file left by an earlier skill, the edit log
    and the backups as the build left them (the rendering never depends on the order skills run in)."""
    d = demo()
    if d.get("db_changed"):  # a setup changed the database (open_finish): the copy goes back first
        shutil.copyfile(d["db"] + ".orig", d["db"])
        os.remove(d["db"] + ".orig")
        d["db_changed"] = False
    shutil.rmtree(os.path.join(d["work"], "editlog", "health"), ignore_errors=True)
    for name in os.listdir(d["work"]):
        path = os.path.join(d["work"], name)
        if os.path.isfile(path) and name not in d["keep"]:
            os.remove(path)
    _restore_log_and_backups()


def example_args(skill: dict, k: int = 0) -> dict:
    """The skill's arguments on the demo: defaults, then meta.json example_args ({work} = the work folder); k > 0:
    then the args of more_examples[k - 1]."""
    work = demo()["work"]
    args = {a["name"]: a.get("default") for a in skill["meta"].get("args", [])}
    more = [x["args"] for x in skill["meta"].get("more_examples", [])[k - 1:k]] if k else []
    for given in [skill["meta"].get("example_args") or {}] + more:
        for name, v in given.items():
            args[name] = v.replace("{work}/", work + os.sep).replace("{work}", work) if isinstance(v, str) else v
    return args


def n_examples(skill: dict) -> int:
    """Golden runs of a skill: example_args (published as example.md), then each of meta.json more_examples."""
    return 1 + len(skill["meta"].get("more_examples", []))


def mask(text: str) -> str:
    """The work folder written as WORK_SHOWN (example.md must not depend on the temp folder)."""
    work = demo()["work"]
    for w in sorted({work, work.replace("\\", "/"), os.path.realpath(work)}, key=len, reverse=True):
        text = text.replace(w, WORK_SHOWN)
    return text.replace(WORK_SHOWN + "/", WORK_SHOWN + "\\")  # a file in it reads the same on Linux and Windows


def golden(skill: dict, k: int = 0) -> tuple[str, dict, dict]:
    """(rendering, step results, raw slot values) of a skill on the demo project (example_args of meta.json; k > 0:
    more_examples[k - 1])."""
    d = demo()
    errs = problems(skill, d["params"])
    if errs:
        raise ValueError(f"src/{skill['name']}: " + "; ".join(errs))
    reset_outputs()
    more = skill["meta"].get("more_examples", [])[k - 1] if k else {}
    setup = more.get("golden_setup", skill["meta"].get("golden_setup"))
    if setup:
        SETUPS[setup]()
    args = example_args(skill, k)
    results = run_steps(skill["spec"], args, d["call"], numeric_args(skill["meta"]), built_args(skill["meta"]))
    bad = check_results(skill["spec"], results)
    if bad:
        raise ValueError(f"src/{skill['name']}: " + "; ".join(bad))
    return mask(render(skill, results, args)), results, slot_values(skill["spec"], results)


def verify(name: str) -> list[str]:
    """Every problem of one skill: source, rendering, the app's limits and house rules, oracles."""
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import catalog
    from oracles import compare
    from p6mcp import shop, skills
    skill = load(name)
    try:
        text, results, raw = golden(skill)
    except (ValueError, Missing) as e:
        return [str(e)]
    errs = compare(name, skill, results, raw, example_args(skill), demo())
    for k in range(1, n_examples(skill)):  # more golden runs: oracles only (not published)
        try:
            more = golden(skill, k)
        except (ValueError, Missing) as e:
            errs.append(f"example {k + 1}: {e}")
            continue
        errs += [f"example {k + 1}: {e}" for e in compare(name, skill, more[1], more[2], example_args(skill, k), demo())]
    item = catalog.core_item(skill, text)
    errs += [f"limits: {e}" for e in skills.check_skill(item, strict=True)]
    errs += [e for p, t in [("template.md", item["template"])] + [(f["path"], f["text"]) for f in item["files"]]
             for e in catalog.text_problems(p, t)]
    house = getattr(skills, "house_problems", None)
    if house is not None:
        errs += house(skills.from_config(shop.to_stored(item)), lambda t: demo()["params"].get(t, ()))
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="golden")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("name")
    r.add_argument("--example", type=int, default=1, help="golden run: 1 = example_args, 2 = more_examples[0]...")
    sub.add_parser("verify").add_argument("name")
    sub.add_parser("check")
    a = ap.parse_args(argv)
    if a.cmd == "render":
        sys.stdout.write(golden(load(a.name), a.example - 1)[0])
        return 0
    if a.cmd == "verify":
        errs = verify(a.name)
        for e in errs:
            print(e, file=sys.stderr)
        print(f"{a.name}: {'OK' if not errs else f'{len(errs)} problem(s)'}")
        return 1 if errs else 0
    bad = 0
    for name in names():
        text = golden(load(name))[0]
        path = os.path.join(ROOT, "skills", name, "reference", "example.md")
        current = read_text(path) if os.path.isfile(path) else None
        if current != text:
            bad += 1
            print(f"skills/{name}/reference/example.md differs from the rendering: run python tools/catalog.py build",
                  file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
