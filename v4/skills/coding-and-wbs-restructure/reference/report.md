# Coding and WBS restructure of {project} (dry run)

Nothing was written: these are dry runs. The changes are applied only after your explicit yes.

[if: codes_error]
Code change: {codes_error}
[end if]

## Activities selected

The rule selects {codes_matched} activities; {codes_excluded} left out by exclude; {codes_to_change} to change.

[table: sample]

## Code change

[if: codes_refuse]
The code change would be refused as it is: see the reasons below.
[end if]

[table: codes_plan]

[table: codes_reasons]

## WBS move

[if: move_error]
WBS move: {move_error}
[end if]
[if: move_refuse]
The move would be refused as it is: see the reasons below.
[end if]

Activities to move: {move_to_change}.

[table: move_plan]

[table: move_reasons]

A move changes no activity date; P6 recomputes the WBS summaries at the next F9: press F9 after applying it.

## Question

Apply the code change and the WBS move listed above? Answer yes to apply them, or name the activities to leave out. A part that would be refused, or that did not run, applies nothing.
