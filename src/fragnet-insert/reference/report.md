# Fragnet insert into {project} (dry run)

Data date {data_date}, last schedule run (F9) {last_f9}. Nothing was written: this is a dry run. The fragnet is written only after your explicit yes.

[if: stale]
Warning: {project} was changed after its last F9: its dates are out of date, and so is the analysis below. Press F9 in P6, then run this skill again.
[end if]
[if not: engine_trusted]
Warning: this server's CPM engine matches the last F9 on {match_rate} of the open activities (below 0.99): the dates and delays below are indicative only.
[end if]

## What the fragnet does (engine, in memory)

Project finish {finish_before} without the fragnet, {finish_after} with it: a delay of {finish_delay_wd} working days of the project calendar ({finish_delay_cd} calendar days). The fragnet drives the project finish: {drives_finish}.

[table: fragnet]

## What will be written

[if: add_error]
Nothing to write: {add_error}
[end if]
[if: add_refuse]
Writing the fragnet would be refused as it is: see the reasons below.
[end if]

[table: add_plan]

[table: add_reasons]

The new activities are Not Started; their dates sit at the data date {add_data_date} until F9 in P6, which schedules them as analysed above.

## Question

Write this fragnet into {project}? Answer yes to write it. To change it, give the new fragnet: the analysis and the dry run run again.
