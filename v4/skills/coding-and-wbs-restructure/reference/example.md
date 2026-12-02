# Coding and WBS restructure of DEMO-SS225 (dry run)

Nothing was written: these are dry runs. The changes are applied only after your explicit yes.

## Activities selected

The rule selects 13 activities; 1 left out by exclude; 12 to change.

| Activity |
|-|
| COM-PRE-1010 - 63 kV GIS high-voltage test |
| COM-PRE-1020 - Power transformer TR1 tests |
| COM-PRE-1030 - Power transformer TR2 tests |
| COM-PRE-1040 - 225 kV cable sheath and high-voltage tests |
| COM-PRE-1050 - Protection relay secondary injection tests |
| COM-PRE-1060 - Control and interlocking functional tests |
| COM-PRE-1070 - SCADA point-to-point tests |
| COM-PRE-1080 - Telecom and teleprotection tests |
| COM-PRE-1090 - Auxiliary systems tests (AC/DC, batteries) |
| COM-PRE-1100 - Fire protection system tests |
| COM-PRE-1110 - Earthing resistance measurements |
| COM-PRE-1120 - Metering tests |

## Code change

| Code change |
|-|
| Set 12 activity code value(s) in DEMO-SS225 (where=: 13 activities matched, 1 excluded) |
|   COM-PRE-1010 'Phase': None -> 'TC' |
|   COM-PRE-1020 'Phase': None -> 'TC' |
|   COM-PRE-1030 'Phase': None -> 'TC' |
|   COM-PRE-1040 'Phase': None -> 'TC' |
|   COM-PRE-1050 'Phase': None -> 'TC' |
|   COM-PRE-1060 'Phase': None -> 'TC' |
|   COM-PRE-1070 'Phase': None -> 'TC' |
|   COM-PRE-1080 'Phase': None -> 'TC' |
|   COM-PRE-1090 'Phase': None -> 'TC' |
|   COM-PRE-1100 'Phase': None -> 'TC' |
|   COM-PRE-1110 'Phase': None -> 'TC' |
|   COM-PRE-1120 'Phase': None -> 'TC' |

No reason to refuse.

## WBS move

Activities to move: 12.

| Move |
|-|
| Move 12 activities to another WBS in DEMO-SS225 (where=: 13 activities matched, 1 excluded) |
|   COM-PRE-1010 '63 kV GIS high-voltage test': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1020 'Power transformer TR1 tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1030 'Power transformer TR2 tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1040 '225 kV cable sheath and high-voltage tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1050 'Protection relay secondary injection tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1060 'Control and interlocking functional tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1070 'SCADA point-to-point tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1080 'Telecom and teleprotection tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1090 'Auxiliary systems tests (AC/DC, batteries)': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1100 'Fire protection system tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1110 'Earthing resistance measurements': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |
|   COM-PRE-1120 'Metering tests': WBS DEMO-SS225.COM.PRE -> DEMO-SS225.COM |

No reason to refuse.

A move changes no activity date; P6 recomputes the WBS summaries at the next F9: press F9 after applying it.

## Question

Apply the code change and the WBS move listed above? Answer yes to apply them, or name the activities to leave out. A part that would be refused, or that did not run, applies nothing.
