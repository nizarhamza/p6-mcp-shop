Portfolio review of the projects of EPS {eps} and the EPS below it, read only: each project's finish against its baseline and must finish date, float, % complete, SPI, CPI and DCMA grade, worst first, with the portfolio totals. Nothing is written to the database.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo database (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
[steps]

[rules]

[word]

For this skill:
- The counts of the "At a glance" list come from the totals of the call, which cover every project of the EPS
  even when the table shows only the first page.
- dcma=true makes the call slower on large projects (about a second each): it is part of the review.
