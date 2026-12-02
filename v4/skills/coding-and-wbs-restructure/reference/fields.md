# Fields of Coding and WBS restructure

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. codes = p6_update_activity_codes(project="{project}", where=<the activity filter>, exclude=["{exclude}"], set={"code_type": "{code_type}", "code_value": "{code_value}"}): dry run of the code value on every activity the rule selects (nothing is written). <the activity filter> is a JSON value you build from the argument filter as this skill says (never its text). In exclude=[...], write one list item per value of the argument exclude (values separated by commas: "A,B" gives "A", "B"); leave exclude out when it is empty. Make this call only when <code_type> is given; when it is empty, skip it (its fields are null). If this call returns an error, keep its message as codes.error (its other fields are null).
2. move = p6_move_activities(project="{project}", where=<the activity filter>, exclude=["{exclude}"], set={"wbs": "{wbs}"}): dry run of the move of every activity the rule selects to that WBS node (nothing is written). <the activity filter> is a JSON value you build from the argument filter as this skill says (never its text). In exclude=[...], write one list item per value of the argument exclude (values separated by commas: "A,B" gives "A", "B"); leave exclude out when it is empty. Make this call only when <wbs> is given; when it is empty, skip it (its fields are null). If this call returns an error, keep its message as move.error (its other fields are null).
Leave out an argument whose value is empty (code_type, code_value, exclude, wbs).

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
- {filter}: The rule that selects the activities: the filters of p6_query_activities (name_contains, code_prefix, wbs_name_contains, status, max_total_float_days, start_after, finish_before, code_type with code_value, udf_filter), all to hold, as given; the calls take <the activity filter> built from it
- {exclude}: Activity IDs the rule selects that must not change, separated by commas (empty: none), as given
- {code_type}: Activity code type to assign (empty: no code change), as given
- {code_value}: Code value of that type to assign (its short name or its name), as given
- {wbs}: WBS node to move the activities to, as p6_list_wbs shows its code (empty: no move), as given

## Units

- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| codes_error | codes.error |  | text | n/a | why the code dry run did not run (no code type given, no activity matched, more than 500) |
| codes_matched | codes.filter.matched | count | int | n/a | activities the rule selects |
| codes_excluded | codes.filter.excluded | count | int | n/a | of them, left out by exclude |
| codes_to_change | codes.filter.to_change | count | int | n/a | activities the code dry run covers |
| codes_refuse | codes.would_refuse |  | flag | n/a | applying the code dry run would be refused |
| move_error | move.error |  | text | n/a | why the move dry run did not run (no WBS given, no activity matched, more than 500) |
| move_to_change | move.filter.to_change | count | int | n/a | activities the move dry run covers |
| move_refuse | move.would_refuse |  | flag | n/a | applying the move dry run would be refused |

## Table sample

The first activities the rule selects (Activity ID - name), exclude left out.

Rows: codes.filter.sample, in the order returned, at most 20 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 20 items, add the line: Only the first 20 activities are shown.
No rows: write 'No activity selected.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | (the row itself) |  | text | n/a |  |

## Table codes_plan

The plan of the code dry run: its first line, then one line per activity.

Rows: codes.would_do, in the order returned, at most 40 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 40 items, add the line: Only the first 40 plan lines are shown.
No rows: write 'No code change.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Code change | (the row itself) |  | text | n/a |  |

## Table codes_reasons

Why applying the code dry run would be refused.

Rows: codes.refuse_reasons, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 reasons are shown.
No rows: write 'No reason to refuse.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Reason | (the row itself) |  | text | n/a |  |

## Table move_plan

The plan of the move dry run: its first line, then one line per activity.

Rows: move.would_do, in the order returned, at most 40 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 40 items, add the line: Only the first 40 plan lines are shown.
No rows: write 'No move.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Move | (the row itself) |  | text | n/a |  |

## Table move_reasons

Why applying the move dry run would be refused.

Rows: move.refuse_reasons, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 reasons are shown.
No rows: write 'No reason to refuse.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Reason | (the row itself) |  | text | n/a |  |

## Cross-checks (equal values)

- both dry runs cover the same activities: codes.filter.to_change = move.filter.to_change
