# E055 results

The corrected offline check passed from definition commit `f795d0c`:

```sh
python3 experiments/E055-alternate-contact-routes/check_v2.py
```

It validates41 unique source/evidence pins, reproduces three fact artifacts
exactly, verifies the revealed-block audit, and independently compares875
selected entrance fields, eight destination records and64 prior entry
durations. Counts below overlap; they are not new or unique controller trials.

| Separate route check | Evidence and bounded finding |
| --- | --- |
| Powered pipe route |332 loaded8-4 columns contain no ordinary breakable brick. Crouched Mario has the same pipe probes; the small-Mario4-2 route already clears the proposed ceiling gap at full speed. No acquisition-repaying route established.|
| Alternate entrance pose |35 R000 observations and64 E039 entries support the ordinary mode2 reset/emergence. Prospective destination changes after initialization cannot move the current entrance. A different mode writer remains missing.|
|8-4 shell/bounce route |3380 retained gravity fields and36 FCEUX fields checked. Ordinary first-pair apexY141–142 cannot clear the pipe requiringY139. Existing two-stomp coverage cannot be combined freely with lower gravity. Later-pair bounce is at least6px too low under the generous deadline bound.|
|8-2 final paratroopa shell |Both retained slot3 FCEUX histories reachY61, one pixel above R000, but the high stair requiresY59. Initialization retains vertical state; separately audited prior occupants supply no demonstrated stronger launch. Ordinary conversion/flight also costs time and height.|
| Revealed hidden block |12640 E044 RAM rows and414 E038 entry RAM snapshots show no activation. Compact intermediate beam rows do not establish discarded-state coverage. The conditional activation→floor→block→pipe route needs at least16184, after the earlier16183 target.|

The hidden-block head predicate was corrected during source review: the returned
coordinate nibble belongs to Mario, so the relevant heights are126/127 or132–141.
The126/127 same-block foot contact can eject horizontally but does not establish
a fresh grounded jump. The bound explicitly excludes an earlier position gain,
an enemy bounce or another vertical writer; it is not a universal route bound.

## Failed source-table check and correction

The initial combined check from `efa4316` passed its fact reproductions and
hidden-block comparison, then rejected one entrance source record. The supplied
table placed the last castle record at4592 instead of4336 because it failed to
carry the page-selection flag from the preceding explicit page command.
R00017497 selects that destination at camera4096, independently confirming4336.

The original table, facts, definition and checker remain immutable. Corrected
files and a version2 checker were committed before the successful recheck.
`check-attempts.json` records both outcomes; the old command's deliberate failure
must not be mistaken for the current verification result. Destination values,
entrance-mode conclusions and all historical timing scores are unchanged.

## Decision

No new controller family was justified by these five inspected routes, and
none was run. No game state, ROM, emulator or shared harness was changed.
R000 remains17,868 displayed frames. This completed audit narrows follow-up
work; it neither proves global optimality nor achieves the faster-TAS goal.
