# E044 — Recover the earlier grounded state after the first Paratroopa

**Defined, not run.** Exactly31 histories test the measured hold5 landing before
the next pipe. The original pilot's hold5 is a distinct setup, not a timing gain:
it grounds on16086 at X2228.5625/Y176, raw/cache40, force88, facing2/moving1,
camera2116. Its X and camera equal R000 at that frame. The inherited A remains
held; the first inherited horizontal loss occurs16087.

The full original-start parent is
`../candidates/hold-5.fm2`, SHA256
`a926a2d945e45865c9a21b77a3f1bbae2264c98d866dc644a48e902cd40421c8`.
It differs from R000 only by adding A16041. The native pilot and observation
were completed from definition commit4095620; exact provenance, local input
paths/hashes and measured branch/landing fields are in `source-evidence.json`.
No independent FCEUX claim is made here.

## Why this continuation is distinct

All three changed pilot holds stomped slot0 at16069. Holds6/7 also stomped
slot1 at16083, but retained falling force144 and struck the next pipe too low.
Hold5 instead lands at full running speed before that obstacle. A fresh grounded
A edge initializes a new jump's force, fractions and origin; the earlier stomp
only resets vertical speed. See verified `prg.asm4910–4997,10665–10700`.

The earliest recovery jump16087 retains facing2: jump dispatch occurs before
the grounded-facing update. Later launches permit an intervening Right ground
frame to set facing1. The launch times therefore also test a concrete facing
and force distinction. A release on16086 makes the A edge fresh; the actual
landing and jump acceptance still require observation.

## Fixed family and preservation

Branch after16085 and evaluate every history through16420. One noop plus
launch **j=16087,16088,16089,16090,16091** crossed with A holds
**6,8,10,12,16,24** gives exactly31 entries,30 changed histories.

For each changed history, set Right+B and clear Left throughout16086–16133.
Release A on16086, hold A only on j through j+hold−1, then release it through
16133. Preserve Down, Up, Start, Select and every controller2/command/header
byte. Preserve all rows through16085 and from16134 onward exactly. This is
replacement of48 controller rows, not insertion or suffix retiming. The generator
independently reconstructs all31 complete movie hashes and checks preservation.

The standard bounded harness is sufficient. There are10,385 explicit postbranch
frame advances, plus670 for its direct/repeated parent controls. The observer
replays precisely the same31 inputs and its own two parent controls. There is no
adaptive branching, conditional entry, new model enumeration or automatic repair.

## Geometry and scoring

The loaded pipe atX2272–2303 has topY160, supporting small Mario atY128 for
integerX2260–2300. At unchanged raw40, that support interval begins16099 and
ends after16114. At the first side overlap, Y≤135 avoids the pipe row160 sampled
by the +24 side probe. A descending foot contact in Y128–132 can align to128.
The gap atX2304–2351 has no floor; the next floor begins2352. Right-foot support
starts at integerX2340, first reached16131 at unchanged running X. These are
geometry/reference bounds, not predictions of the changed controller histories.

Retain a useful actual Y128 landing on the pipe or safe post-gap Y176 ground
by16131/32 with sufficient X/speed, even if the inherited later suffix fails.
Compare each state with R000 on the same frame, including facing, cache, force,
vertical phase, camera and enemies. Holds6–24 bracket short/higher arcs and
their release timing; extra enemy collisions may change the path.

The primary score is **correct next-room control before16354**: world7,
level3, mode1/task3, engine8, castle type3, pointer101/entrance12 and player
page12. Merely setting destination bytes or entering engine3 is insufficient.
The hold5 parent never reaches this target by16420, so blank harness-relative
savings must not be interpreted as a comparison with R000. Any actual earlier
correct room earns a separately defined full continuation and original-start
FCEUX timing verification. No full-run gain is currently claimed.

## Observation and checks

`observe.lua` copies the frozen pilot worker byte-for-byte except its explicit
branch/end/count assertion, now16085/16420/31. Its original header describes
the pilot origin. All175 watches, full savestate restores, noop comparisons,
repeated parent and RAM logging logic remain unchanged. The local Python wrapper
validates the exact completed harness job and movie/tool/ROM hashes before replay.

The planned checks are10,720 full2KiB snapshots and1,876,000 watched values;
335 noop full-RAM pairs;32 terminal and target pairs;336 historical full-RAM
pairs including the16085 branch; and58,800 historical watched-value pairs from
the completed hold5 observation. A full-RAM comparison does not establish
complete machine-state equivalence or independent cross-emulator verification.

Definition files and source inputs are pinned before execution. Frozen definition
pins must be verified historically if this README is later updated with results.
No trial may start until root reviews, commits and explicitly releases it.

```sh
python3 experiments/E044-upstream-paratroopa/recovery/check_definition.py
python3 scripts/try_inputs.py --config experiments/E044-upstream-paratroopa/recovery/config.json --movie experiments/E044-upstream-paratroopa/candidates/hold-5.fm2 --out local/experiments/E044/recovery-001 --timeout 180
python3 experiments/E044-upstream-paratroopa/recovery/observe.py --run local/experiments/E044/recovery-001 --out local/experiments/E044/recovery-observed-001
```

Stop after these31 entries and their exact observations. Preserve useful complete
movies and diagnose any next failure read-only; no further inputs are authorized
by this definition. Root owns Git, global metadata, FCEUX and promotion.
