# Look-ahead workbook of {project}

File written: {file}. The P6 database was not changed.

Window from {window_from} to {window_to} (end excluded): {window_days} calendar days from the data date {data_date}. Last schedule run (F9) {last_f9}. Dates and float come from that run: open activities use their remaining dates, LOE and WBS summary activities are left out.

[if: stale]
Warning: this project was changed after its last F9. The workbook shows the dates, float and critical flags of the last F9: open P6, press F9, then export again.
[end if]

## What the workbook holds

- Activity rows: {n_acts}, grouped in {n_bands} WBS bands (P6 order).
- Bar grid: {grid_used}, {n_cols} columns; data date line in column {dd_col}.
- In progress: {in_progress}; starting: {starting}; finishing: {finishing}; spanning the whole window: {spanning}. These categories overlap (an activity can be in progress and finishing): they do not add up to the activity rows.
- Critical: {critical} ({critical_definition}).

## Weeks of the window

[table: weeks]

## Critical activities of the window

Forecast start is the actual start of an activity in progress, else its remaining start; forecast finish is its remaining finish.

[table: critical]

## Warnings

[table: warnings]

## How to use the file

- One sheet, landscape A3 fit to width, the header rows repeated on every page and the panes frozen at the first activity and the grid.
- Bars: critical in red, not critical in blue, completed in gray, milestones as a diamond; non-work days of the project calendar are shaded in a day grid.
- Every figure comes from the last F9: after changes in P6, press F9 and export again.
