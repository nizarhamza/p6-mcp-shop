"""Oracles of monthly-progress-report: its calls are those of progress-earned-value (sum, pc), milestone-tracker
(ms), weekly-update-review (cp) and trend-report (t), with the same arguments, so each slot and table takes the
oracle of the skill it comes from (SQL on P6's tables, never the app's code). Trend slots carry the prefix trend_."""

from __future__ import annotations

from oracles import milestone_tracker as ms
from oracles import progress_earned_value as pev
from oracles import trend_report as tr
from oracles import weekly_update_review as wur


def _trend(fn):
    """A trend oracle, null (as the skipped call's fields) when updates is empty."""
    return lambda o: fn(o) if (o.args.get("updates") or "").strip() else None


def _trend_rows(fn):
    return lambda o: fn(o) if (o.args.get("updates") or "").strip() else []


SLOTS = {
    **{k: pev.SLOTS[k] for k in ("data_date", "last_f9", "stale", "bl_used", "units_pct", "physical_pct",
                                 "bl_planned_pct", "earned_pct", "spi", "currency", "cost_cpi", "cost_spi", "cost_eac",
                                 "cost_vac", "pc_error")},
    **{k: wur.SLOTS[k] for k in ("scheduled_finish", "must_finish", "vs_must_wd", "vs_bl_cd", "vs_bl_wd",
                                 "cp_definition", "critical", "neg_float")},
    **{k: ms.SLOTS[k] for k in ("n_milestones", "n_completed", "n_open", "n_late", "n_open_late")},
    **{"trend_" + k: _trend(tr.SLOTS[k]) for k in ("total", "first_dd", "last_dd", "last_vs_prev")},
}

TABLES = {"periods": pev.TABLES["periods"], "milestones": ms.TABLES["all"], "critical": wur.TABLES["critical"],
          "trend": _trend_rows(tr.TABLES["updates"])}
