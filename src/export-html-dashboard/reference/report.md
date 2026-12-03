# HTML dashboard of {project}

File written: {file}. The P6 database was not changed. Open it in any browser, offline too, or share the file.

Data date {data_date}, last schedule run (F9) {last_f9}. Baseline: {bl_used}. Progress weighted by {weight_used}.

[if: stale]
Warning: this project was changed after its last F9. The page shows the dates, float and critical path of the last F9: open P6, press F9, then export again.
[end if]

[if not: bl_used]
No baseline: the planned curve, the SPI and the baseline variances stay empty. Set a project baseline in P6 or pass baseline= to fill them.
[end if]

## Headline (as the page shows it)

- Planned {planned_pct}, earned {earned_pct}, SPI {spi}.
- Forecast finish {fc_finish}; baseline finish {bl_finish}, variance {finish_wd} working days of the project calendar.
- Must finish by {must_finish}, variance {must_wd} working days of the project calendar.
[if: currency]
- Cost ({currency}): budget at completion {bac}, CPI {cpi}, estimate at completion {eac}.
[end if]

## Contents

- Activities: {n_acts}; WBS nodes: {n_wbs}; relationships: {n_links}; activity code types: {n_codes}; resources: {n_rsrc}.

## Notes

[table: notes]

## Warnings

[table: warnings]

## How to use the page

- Tabs: overview, progress, cost (when the project has costs), resources, critical path, WBS, activity codes, activities and milestones.
- The filters (WBS, activity codes, status, criticality, float path, text) recompute every figure for the activities kept; the link in the address bar keeps the view and the filters.
- Click an activity for its dates, float, cost, resources and links. The theme button switches light and dark; print gives an A3 landscape page.
- Every figure comes from the last F9: after changes in P6, press F9 and export again.
