# E047 results

The fixed pilot confirms a **1.125px castle-walk improvement**, but correct1-2
control remains2486. The attempted upstream acceleration coupling instead
lands on the flag base early atY160 and reaches1-2 at2507, **21 frames later**.
Both useful histories are retained. The selected moving-direction history also
completes an original-start FCEUX replay at the unchanged displayed17868 finish.

## Measured outcomes

| Entry | First base ground | First flag grab | Engine5 | Star task2 | Task4/timer6 | Correct1-2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Automatic baseline / noop | 1285/Y176 | 1288/Y164 | 1288 | 1414 | 1817 | 2486 |
| grab-right | 1285/Y176 | 1288/Y164 | 1288 | 1414 | 1817 | 2486 |
| phase-six | 1285/Y176 | 1288/Y164 | 1288 | 1414 | 1817 | 2486 |
| phase-six-grab-right | 1285/Y176 | 1288/Y164 | 1288 | 1414 | 1817 | 2486 |
| early-phase-four-grab-right | 1281/Y160 | 1282/Y160 | 1344 | 1446 | 1849 | 2507 |

`phase-six-grab-right` enters the flag with moving direction1 and fraction.4375,
versus R000's moving2 and fraction.3125. Both timed climbing switches preserve
that direction. At1336 the candidate is X3179.4375, facing2/moving1; its first
walking update reaches raw1, while R000 remains raw0. At1413 the candidate is
X3266.75 versus3265.625, confirming the predicted1.125px gain. It is still.25px
short of the source-derived integer3267 collision threshold, so both first reach
StarFlagTask2 at1414. The clock and next-section boundary do not improve.

The early coupling confirms the competing contact prerequisite. Added
Right1078 gains5/16px by1081 and retains that lead through1176. At1281 Mario is
X3156.25 and landsY160, while R000 is X3155.9375/Y161 and still airborne. The
earlier right-foot contact changes the original clip before its intended force
and direction setup can be used. The ordinary Y160 grab at1282 enters engine4
and waits until1344 for engine5. This is a measured negative coupling, not a
claim that all vertical/contact repairs are impossible.

## Evidence checks and retained inputs

The run started from clean definition commit
`441c35a9a3566d827cb8436fdd79b2b76affe7e6`. Its ignored local output is
`local/experiments/E047/pilot-001/`. The independent audit verified:

- All18 definition pins, runtime hashes and eight recorded output hashes.
- Six byte-exact full FM2 exports, representing five distinct input movies;
  edits match the frozen definition and preserve all other rows and data.
- Six episodes, one replay control,11,738 total updates and1,523 comparison
  frames; the runner completed its baseline repeat successfully.
- All540 trace,31 event and six terminal snapshots contain2048 RAM bytes.
  All1,739 watched values match their RAM, and current event predicates, reference
  labels/kinds and parent/reference deltas agree with the definition.
- Baseline and noop match in92 unique full-RAM snapshots each. Across those
  184 samples, all8,096 values for44 historical E017 fields match the retained
  R000 trace. This is field-level historical agreement, not full cross-core
  state equivalence.

No episode reports the configured death/engine-failure signal through2600.
The independent correct1-2 reference is2486; only the early-ground history is
later. No record or calibrated finish saving is established here.

The compact [results evidence](evidence/results.json) contains source/output
hashes, all event timings, selected RAM-state summaries and validation counts.
The selected complete movies are:

- [Moving-direction partial gain](candidates/phase-six-grab-right.fm2), SHA-256
  `ca4132c42fbb83e5ea327ee9d523e0ba6cb10bdc4deb2648b0ec44c9e88e3a54`.
- [Early-ground coupling](candidates/early-phase-four-grab-right.fm2), SHA-256
  `7139965e7cb93b21e54b50b6564e998510848c4f53748298e360e41202b92620`.

## Separate FCEUX full-finish verification

The root-run, original-start replay of `phase-six-grab-right` completed in pinned
FCEUX2.8.0, NTSC/original PPU, from the same clean definition commit. It reaches
underwater control16719, internal axe/victory17867, displayed endpoint17868 and
the later completion check18757. These match R000; the verified finish saving
is **zero frames**. The early-ground history has no full-finish claim here.

The independent comparison audit checked the candidate, ROM, emulator,
measurement scripts, measurement JSON and full trace against their hashes, and
verified the event CSV. Across92 distinct retained native frames, all20 FCEUX
fields—including visible OAM count—match, for1,840 exact values. This is
field-level agreement, not full-machine identity. Root inspected the displayed
endpoint; the audit also verified that the17867,17868 and17869 PNGs are
byte-identical to the calibrated E001 images.

The unchanged [FCEUX comparison](evidence/fceux-comparison.json) pins the
measurement and comparison counts. Full trace, measurement and images remain
under ignored `local/experiments/E047/fceux-finish-001/`. The native results JSON
retains its explicitly separate native-only scope.

The independent audits and packaging introduced no additional gameplay histories
or emulator runs.
