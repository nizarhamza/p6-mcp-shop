# Look-ahead workbook of DEMO-SS225

File written: C:\P6\demo\DEMO-SS225-lookahead.xlsx. The P6 database was not changed.

Window from 2026-10-26 08:00 to 2026-11-16 08:00 (end excluded): 21 calendar days from the data date 2026-10-26. Last schedule run (F9) 2026-10-26 17:30. Dates and float come from that run: open activities use their remaining dates, LOE and WBS summary activities are left out.

## What the workbook holds

- Activity rows: 16, grouped in 12 WBS bands (P6 order).
- Bar grid: day, 22 columns; data date line in column I.
- In progress: 11; starting: 5; finishing: 7; spanning the whole window: 0. These categories overlap (an activity can be in progress and finishing): they do not add up to the activity rows.
- Critical: 2 (project setting CT_TotFloat: total float <= 0 h (critical_drtn_hr_cnt); open activities).

## Weeks of the window

| Week | From | To (excluded) |
|-|-|-|
| 1 | 2026-10-26 08:00 | 2026-11-02 08:00 |
| 2 | 2026-11-02 08:00 | 2026-11-09 08:00 |
| 3 | 2026-11-09 08:00 | 2026-11-16 08:00 |

## Critical activities of the window

Forecast start is the actual start of an activity in progress, else its remaining start; forecast finish is its remaining finish.

| Activity | Status | Categories | Forecast start | Forecast finish | Total float (d) |
|-|-|-|-|-|-|
| PRC-GIS225-1040 - 225 kV GIS - manufacturing | TK_Active | in_progress | 2026-07-16 | 2027-01-27 | -5.0 |
| PRC-TR-1040 - Power transformers 225/63 kV - manufacturing | TK_Active | in_progress | 2026-07-30 | 2027-04-02 | -36.0 |

## Warnings

No warning.

## How to use the file

- One sheet, landscape A3 fit to width, the header rows repeated on every page and the panes frozen at the first activity and the grid.
- Bars: critical in red, not critical in blue, completed in gray, milestones as a diamond; non-work days of the project calendar are shaded in a day grid.
- Every figure comes from the last F9: after changes in P6, press F9 and export again.
