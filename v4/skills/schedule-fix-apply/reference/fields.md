# Fields of Schedule fix apply

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. dg = p6_dangling(project="{project}", limit=15): open starts and open finishes with a suggested link, and every suggestion as one item list.
2. rd = p6_redundant_links(project="{project}", categories=["transitive", "duplicate", "marked_deleted"], limit=15): redundant links, and the ones that can go safely.
3. add = p6_add_relationships(project="{project}", items=<dg.fix_items>): dry run of every suggested link (nothing is written). <dg.fix_items> is the field fix_items of the result of dg: when it is null, missing or an empty list, skip this call (its fields are null). If this call returns an error, keep its message as add.error (its other fields are null).
4. del = p6_delete_relationships(project="{project}", ids=<rd.fix_ids>): dry run of the removals (nothing is written). <rd.fix_ids> is the field fix_ids of the result of rd: when it is null, missing or an empty list, skip this call (its fields are null). If this call returns an error, keep its message as del.error (its other fields are null).

## Formats

- text: the value as returned
- int: the whole number, a comma between thousands: 1,227
- date: the first 10 characters: YYYY-MM-DD
- datetime: the first 16 characters: YYYY-MM-DD HH:MM
- n0: the number as written in the result rounded to a whole number, halves away from zero, a comma between thousands: 12,345
- n1: the same to 1 decimal: 12,345.6 (-104274.95 gives -104,275.0)
- n2: the same to 2 decimals: 12,345.67
- pct1: the same to 1 decimal, then %: 49.7%
- flag: yes for true, no for false
- id_name: the two fields joined: ID - Name (the ID alone when the name is null, the none text when the ID is null)
- list: the items of the list in their order, joined by a comma and a space: in_progress, finishing
- A null value is written as the slot's or column's none text (n/a unless stated).
- [if: slot] is true for true, a number other than 0, a text or list that is not empty.

## Arguments

- {project}: Project ID as shown in P6, as given

## Units

- d: days of each activity's calendar (hours / hours per day)
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | dg.schedule_state.data_date |  | date | n/a | data date of the project |
| last_f9 | dg.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) |
| stale | dg.schedule_state.stale |  | flag | n/a | changed by this server after its last F9 |
| open_starts | dg.counts.start | count | int | n/a | open starts (driven only by FF or SF) |
| open_finishes | dg.counts.finish | count | int | n/a | open finishes (driving only SS or SF) |
| with_suggestion | dg.with_suggestion | count | int | n/a | dangling ends with a suggested link |
| redundant | rd.total | count | int | n/a | redundant links (transitive, duplicate, marked deleted) |
| transitive | rd.counts.transitive | count | int | n/a | FS links implied by an FS chain |
| duplicate | rd.counts.duplicate | count | int | n/a | same pair and type twice |
| marked_deleted | rd.counts.marked_deleted | count | int | n/a | links of activities named as deleted |
| add_error | add.error |  | text | n/a | why the add dry run did not run (no suggestion) |
| add_refuse | add.would_refuse |  | flag | n/a | applying the additions would be refused |
| del_error | del.error |  | text | n/a | why the delete dry run did not run (no safe removal) |
| del_refuse | del.would_refuse |  | flag | n/a | applying the removals would be refused |
| del_open_ends | del.side_effects.count | count | int | n/a | open activities the removals would leave without predecessor or successor |

## Table dangling

Open starts first, then open finishes, by Activity ID, with the link p6_dangling suggests.

Rows: dg.rows, in the order returned, at most 15.
When dg.next_offset is not null, add the line: Showing the first <returned> of <total> dangling ends. (returned and total of dg).
No rows: write 'No dangling start or finish.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Open | kind |  | text | n/a |  |
| Activity | task_code + task_name |  | id_name | n/a |  |
| Suggested predecessor | suggestion.items.0.predecessor_code |  | text | none |  |
| Suggested successor | suggestion.items.0.successor_code |  | text | none |  |
| Type | suggestion.items.0.rel_type |  | text |  |  |
| Lag (d) | suggestion.items.0.lag_days | d | n1 |  |  |

## Table redundant

By first category, then successor and predecessor ID; every category of the link.

Rows: rd.rows, in the order returned, at most 15.
When rd.next_offset is not null, add the line: Showing the first <returned> of <total> redundant links. (returned and total of rd).
No rows: write 'No redundant link.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Predecessor | predecessor + predecessor_name |  | id_name | n/a |  |
| Successor | successor + successor_name |  | id_name | n/a |  |
| Type | type |  | text | n/a |  |
| Lag (d) | lag_d | d | n1 | n/a |  |
| Categories | categories |  | list | n/a |  |
| Drives | drives |  | flag | n/a |  |

## Table add_plan

One row per link the dry run would add, or the reason it cannot.

Rows: add.items, in the order returned, at most 30 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 30 items, add the line: Only the first 30 links to add are shown.
No rows: write 'No link to add.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Would add | plan |  | text |  |  |
| Refused because | error |  | text |  |  |

## Table del_plan

One row per link the dry run would remove, or the reason it cannot.

Rows: del.items, in the order returned, at most 30 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 30 items, add the line: Only the first 30 links to remove are shown.
No rows: write 'No link to remove.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Would remove | plan |  | text |  |  |
| Refused because | error |  | text |  |  |

## Cross-checks (equal values)

- same data date in both reads: dg.schedule_state.data_date = rd.schedule_state.data_date
