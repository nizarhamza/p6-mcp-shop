# Time impact analysis of {project}

Data date {data_date}, last schedule run (F9) {last_f9}. The fragnet below is inserted in memory and the schedule is computed again by this server's CPM engine: nothing is written to the database. Before = the last F9 as stored.

[if not: engine_trusted]
Stop: this server's CPM engine does not reproduce the last F9 of {project} (match rate {match_rate}, {engine_mismatched} open activities differ), so a time impact analysis on it would not be reliable. Run the logic-date-integrity skill, fix the differences or reschedule the project in P6 (F9), then run this analysis again.
[end if]

[if: stale]
Warning: this project was changed after its last F9. The before dates and the analysis start from out of date dates until it is rescheduled in P6 (F9).
[end if]

## The fragnet

[table: edits]

[table: fragnet]

## Impact

- Project finish: before {finish_before}, after {finish_after}; delay {finish_delay_cd} cd, {finish_delay_wd} wd of the project calendar ({impact_calendar}). Finish activity with the fragnet: {finish_activity}.
- Milestones: {ms_delayed} of {ms_total} delayed.

[if: finish_delay_cd]
Warning: the fragnet delays the project finish by {finish_delay_wd} working days.
[end if]

[if not: finish_delay_cd]
The project finish does not move: the fragnet is absorbed by float.
[end if]

[table: milestones]

## Driving path from the fragnet to the finish

[if: drives_finish]
{path_count} activities, from the fragnet to the activities on the project finish: the dates of each one are set by the relationship from the activities listed in Driven by.
[end if]

[if not: drives_finish]
No fragnet activity drives the project finish: the fragnet uses float, it does not set the finish date.
[end if]

[table: path]

## Existing activities

- Critical open activities ({fc_definition}): {critical_before} before, {critical_after} after; {became_critical} become critical.
- Activities whose dates or float move: {changed_total}.

### Activities that become critical

[table: became]

### Activities that move, largest finish change first

[table: changed]

## Assumptions

- Engine match rate with the last F9: {match_rate} (trusted: {engine_trusted}). Assumption flags raised: {flag_count}.
- DCMA checks failed before: {dcma_failed_before}. With the fragnet: {dcma_failed_after}. Newly failed: {dcma_newly_failed}. No longer failed: {dcma_no_longer_failed}.
- {caveat}

### Open ends

[table: open_ends]

## Next step

Nothing was changed in P6: the fragnet exists only in this calculation.

1. Record the fragnet as analysed (the edits above, the data date and the impact) with the delay event, so the analysis can be repeated and reviewed.
2. To put the fragnet into the schedule, work on a copy of the project first: add the activities and their links in P6 (or ask the AI to add them with the MCP tool for new activities when edits are allowed, applied only after a dry run and your explicit yes), reschedule the copy in P6 (F9) and compare its finish with this analysis before changing the live project.
