# Logic fixes for {project} (dry run)

Data date {data_date}, last schedule run (F9) {last_f9}. Nothing was written: these are dry runs. The fixes are applied only after your explicit yes.

[if: stale]
Warning: {project} was changed after its last F9: its dates and float are out of date, and so are the dangling ends and redundant links found from them. Press F9 in P6, then run this skill again.
[end if]

## Dangling ends

Open starts {open_starts}, open finishes {open_finishes}; with a suggested link: {with_suggestion}. A suggestion is the missing half of a ladder (SS with FF), else an FS from or to the closest activity of the same WBS.

[table: dangling]

## Redundant links

Redundant links: {redundant} (transitive {transitive}, duplicate {duplicate}, marked deleted {marked_deleted}). A link that drives its successor is never removed here, nor one whose removal would leave an open activity without a predecessor or a successor.

[table: redundant]

## Links to add

[if: add_error]
No link to add: no dangling end has a suggested link.
[end if]
[if: add_refuse]
The additions would be refused as they are: see the reasons below.
[end if]

[table: add_plan]

## Links to remove

[if: del_error]
No link to remove: no redundant link can go without moving dates or leaving an open end.
[end if]
[if: del_refuse]
The removals would be refused as they are: see the reasons below.
[end if]

[table: del_plan]

Open activities the removals would leave without a predecessor or a successor: {del_open_ends}.

## Question

Apply the links to add and the links to remove listed above? Answer yes to apply them, or name the links to leave out. A section that has nothing to add or remove applies nothing.
