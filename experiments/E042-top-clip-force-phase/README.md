# E042 — Prepare early top-clip force without changing approach motion

## Pilot result: verified force gate and useful fractional leads

The nine entries and unchanged observer completed from clean commit `623ffb1`.
All nine preserve the 30 declared movement fields through6772 (3,780 matching
comparisons). **k6 and k7 retain raw speed40 on6773–6774**, exactly as predicted;
the inherited route has39. Their force after the Left is8 and36 respectively.
They then reach the wall too early: first side reset6787/Y121, versus6790/Y118
for the inherited route. The fixed later contact inputs fail to recover them.

Two smaller changes preserve the top passage and its acceleration recovery:

| Case | X at6843 | X change | Camera separation | Separation change | Speed / Y |
| --- | ---: | ---: | ---: | ---: | --- |
| k0 | 558.9375 | 0 | 132.9375 | 0 | 40 / 112 |
| k1 | 559.0625 | +0.125 | 132.0625 | −0.875 | 40 / 112 |
| k2 | 559.25 | +0.3125 | 132.25 | −0.6875 | 40 / 112 |
| k3–k5 | 466.4375 | −92.5 | 111.4375 | −21.5 | 3 / 176 |
| k6 | 466.1875 | −92.75 | 111.1875 | −21.75 | 2 / 176 |
| k7 | 466.25 | −92.6875 | 111.25 | −21.6875 | 0 / 176 |
| k8 | 558.8125 | −0.125 | 131.8125 | −1.125 | 40 / 112 |

The k1/k2 forward gains have a camera-separation cost; they are not strict
Pareto improvements or timing gains. They are retained as useful changed states.
Their inherited suffix fails at a precise ledge: at6951 the parent is grounded
atX828.9375, while k1 at829.0625 and k2 at829.25 are already falling. Their A6952
cannot start a land jump. Both hit the next wall at6960, die at7135 and later
restart. They have not reached the source pipe, so this failure does not establish
a pipe-entry or saved-scroll limit.

Only k0 reaches correct playable8-1 by8000, tying7933. All592 historical prefix
values, ten full terminal RAM pairs and ten independently derived target frames
match. No pilot-generated movie is a verified run improvement.

Root's independent original-start FCEUX replays now confirm the local k6 and k2
results: 6,018 watched values and two complete branch RAM snapshots match. The
k6 blocking speed reset is6787; earlier calls to the same collision routine
only mask directions. The surviving k2 endpoint at6843 is independently
X559.25/camera427, raw40, groundedY112. Root-owned `verification.py` and
`evidence/verification.json` preserve this verified local mechanism separately
from the pilot catalog. This confirmation does not establish a faster transition
or full run.

`candidates/k1.fm2`, `k2.fm2` and `k6.fm2` retain the two progress states and
integer-speed mechanism witness. `evidence/pilot-entries.csv` records all nine
endpoints/movie hashes/full terminal RAM hashes; `pilot-checkpoints.csv` retains
the decisive state samples; `pilot-summary.json` pins all source output hashes.
All other dumps and complete movies remain under ignored `local/experiments/E042/`.

```sh
python3 experiments/E042-top-clip-force-phase/catalog_pilot.py
```

This checker preserves all23 original definition pins against commit `623ffb1`.
Only this README, outcome metadata and results table may change from those
historical pins; executable definitions and inputs remain unchanged. The original
`check_definition.py` is intentionally a pre-execution check for that checkout.
E042 remains active for separately defined repairs; no further trial is implied
by the pilot outcome. The minimal k1/k2 ledge repair is defined in `ledge/`.

The first four-entry ledge repair has now completed: A6951 starts both jumps,
and their fractional forward leads/raw40 survive through6983. Both then step
off the second ledge before inherited A6984, hit the wall6991 and fail to reach
the source pipe. All408 historical values and six full RAM/target pairs match.
`ledge/catalog.py` preserves that stage; `ledge2/` defines the next exact A-only
repair. The separate `height/` family investigates the earlier k6 contact height;
its inputs are not combined with either ledge repair.

The second four-entry repair also starts both jumps and preserves the forward
leads all the way to source-pipe entry7163. At7141 k1/k2 are X1304.0/1304.1875,
Y84/raw40. Entry at X1349.0625/1349.25 instead of E0171348.9375 sets saved
scroll1 rather than0. The repeated scroll on7164 changes pointer to66/entrance8;
both go to the wrong area, with no correct8-1 by8000. `ledge2/catalog.py`
verifies the surviving leads and failure, with408 historical values and six full
RAM/target pairs. Its source manifests retain dirty=true despite all18 committed
definition pins matching. The exact repaired movies remain available for a
separately defined pipe-brake test; no such extra trial is included here.

## Full replay and reference-suffix repair

The selected k2 pipe route also reaches correct warp7238 and8-1 at7933 in
original-start FCEUX. Its inherited E017 warp-zone translation continues into
the next level through8000, replacing the required LR7934/RA7935 startup.
The full replay therefore fails after the tied transition and has no axe or
late ending by19000. `evidence/finish-inherited.json` preserves that failed
full replay; a section tie is not a completed-run tie.

`finish/` defines one deterministic controller repair: preserve the selected
route through7932, then restore R000's controller-one suffix from7933. Exactly
34 rows change, all through8000; every other byte remains intact. Its replay
restores startup and matches logged movement through8026, but Y diverges8027
and no finish occurs by19000. `finish/results.json` preserves this failed new
history. The separately committed `finish2/` restores the already full-verified
E017 local warp-zone continuation. Its original-start FCEUX replay completes:
axe/victory17867, displayed endpoint17868, late ending18757. Root viewed the
17867/17868/17869 images: sprites disappear17868 and return17869, matching E001.
This is a verified full-run tie, with both earlier failures preserved.

The12-entry `direct-recovery/` family also completed. Removing inherited braking
gives bestX606.8125 at6843, speed40/Y112, camera494/separation112.8125. That is
47.875px ahead of E017, but the missing camera separation remains unresolved.
Its old suffix fails at the first gap after earlier enemy bounces. Seven
`direct-hop/` entries retime that first jump. Five replace the two Goomba
stomps with one middle-Goomba stomp; the earliest lands6889, eleven frames
earlier, atX721.8125/Y112/raw40 without losing X or camera separation.
All five useful full histories are retained even though their inherited gap
continuations still fail. The geometry observations add no new inputs.

Original-start FCEUX now verifies the fast recovery and selected early hop:
8,058 watched values and76 complete RAM snapshots match the native evidence.
The middle stomp occurs6873, ground6889, gap fall6907 and blocking contact6916.
See [evidence/verification-hop.json](evidence/verification-hop.json).
Total executed entries are1784 including both one-entry suffix repairs.
No earlier correct next-section or full-run saving has been established.

The eight-entry `direct-gap/` family then measures the first floating-platform
contact. All six contact histories reach the planned foot contact6916 and lower
floor6931; their best separation is121.9375, short of132. The normal crossing
control instead preserves the entire47.875px forward lead through7055. It lands
the first platform6921 atX801.8125/Y112/raw40, then reaches the later solid pipe
while still running. Its inherited A remains held through7050, so the later
fresh jump comes too late and it hits the pipe on7056. This useful upper route
and three complementary partial-offset states are retained.

Original-start FCEUX independently confirms this upper continuation:8,517
watched values and72 complete RAM snapshots match. The pre-pipe state7045 is
X1111.8125/Y176, raw/cached40 and force128. The actual7056 collision moves Mario
fromX1139.3125 to1138.3125 and sets speed0/timer16. See
[evidence/verification-upper.json](evidence/verification-upper.json).
Executed entries now total1792. The later pipe's approach, geometry and enemy
phase are the next investigation; no new timing gain is claimed.

The four-entry `direct-pipe/` pilot establishes a repeatable offset mechanism.
Both contacts reset speed7059 atY134 and land7065 on the pipe's body atY144.
The selected contact-a state isX1151.25, raw/cache0, facing/moving2 andcamera1034.
B-only input then produces exactly twenty +1px background corrections through
7085, with the camera fixed and the side-collision timer refreshed to16 each
frame. A fresh jump7086 safely leaves beyond the plant's horizontal hitbox.

Original-start FCEUX confirms3,366 watched values and67 complete RAM snapshots,
including every correction and the safe exit. At7110 the witness has
X1197.5/raw24/separation150.5,28.875px behind E017. It demonstrates the mechanism
but saves no time. A separately bounded search may trade some excess offset
for faster acceleration from the actual7065 state. The ordinary passage control
retains speed40 through the first pipe and next hits the taller pipe7095; its
useful approach is also retained. Total executed entries are1796.

The two-entry `ordinary-second-pipe/` continuation clears the taller pipe and
its plant, landing7111 atX1276.75/Y64/raw40. This retains47.8125px of the faster
ordinary route. Its remaining camera separation is only112.75. On7132 the
camera crosses1216 and the destination pointer changes47→66; the later drop
then hits the destination pipe7134 and the inherited route dies. The complete
movie and exact7111 state are retained as native evidence. The two entries add
no correct transition or finish; fixed executed entries now total1798.

The single `interior-search/` pass completed1,216,576 adaptive one-frame branches,
archived1,915 entry transitions and exported32 full movies. All historical,
branch and protected-parent replay checks passed. An earlier startup attempt
failed in job serialization before invoking the emulator and adds zero trials.

No surviving search state improves E017. The earliest recorded exit7101 ties
the protected witness's logged state. At7141 the furthest retained state is
X1235.5625/Y144 with speed−1 and separation148.5625:68.3125px behind E017.
Its0.75px lead over the slow witness costs speed and separation, so it earns no
finish continuation. All prefixes remain recoverable; beam width, ranking,
eligibility and RAM deduplication make this a bounded negative result rather
than an optimality proof. See [interior-search/README.md](interior-search/README.md).

E042 retains useful local states and the verified repeatable pipe correction
as partial findings. The smaller fractional route completes in a verified full
tie, while the faster ordinary route still lacks camera offset. No frame rule
or calibrated finish frame has been saved within these tested bounds.

## Definition before execution

The original plan below defined nine fixed controller histories, branch after
6758 and observe through8000.
The parent is E017's complete `coast-nine-frame-retimed.fm2`, SHA256
`d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d`.
Its measured wrong-warp readiness is 7238 and playable 8-1 is 7933. This retimed
suffix is section-validated; it is not represented as an independently verified
full-run record. Root reviewed and committed this plan before its pilot GO.

The required workflow, progress, scoring, trick setups, toolchain, verified game
code, acceleration reference and E006 hypotheses were read. The existing bounded
harness suffices; the unchanged E026 read-only observer replays the exact job at
the same horizon. No game state, ROM, shared tool or emulator is edited.

## Actual uncovered window and predicted gate

The original-start FCEUX trace in
`local/experiments/E017/physics-camera-recovery-001/trace.csv` records the shared
top-route history. At 6758 Mario is X401.75/Y176, grounded, raw speed40, force184,
cached speed40, facing1/moving1, collision255 and running timer0. The full input
history through 6774 is byte-identical between that trace's `recovery-hop-top`
movie and this full parent, including commands and controller two.

Frames 6759–6766 all execute airborne movement: fresh A starts jumps on 6759
and 6763; 6762 and 6766 land after their airborne movement. The other four frames
start airborne. Each currently includes Right. Retaining B/A while removing
Right is predicted to skip friction without changing capped speed40, jump
edges, facing, vertical motion or camera. Grounded rows 6767 onward stay intact.

The source gate is specific. Each omitted Right skips a 228/256 force addition.
For **k6**, source arithmetic predicts force72 at 6768 instead of160, then force216
before Left6773 instead of48. That Left uses friction208: `216−208` keeps speed40
and force8, whereas the existing `48−208` borrow leaves speed39 and force96.
The direction-neutral jump6774 can retain speed40; both39 and40 select the same
>=28 jump category. These are predictions, not newly observed states.

Relevant source branches are ground/air movement4735–4802, cached jump and
friction selection4910–5048, animation/friction5058–5135 and horizontal
movement6487–6537 in the verified `prg.asm`. The first gate checks movement
equality through 6772, then the predicted speed40 on 6773–6774. Fractional force
and deliberately changed saved input are reported separately.

A read-only review of 80 E008/E017/E018 run manifests found no isolated early
directional/neutral force probe on this prefix. E008 clip grids branch at6768
and edit6771 onward; E017 recovery edits6817 onward and late jump/coast work
begins7105/7110; E018 force work begins7067. E008 did test five wholesale source
transplants shifted−2…+2 over6585–7175. Those varied earlier history but did not
isolate this position-preserving force hypothesis.

## Exact family and evidence controls

`k0` inherits the full parent. For each k from1 through8, remove **only Right**
on consecutive frames6759 through6758+k. Preserve B/A and every other bit,
including simultaneous directions, all commands, controller two, headers,
unlisted rows and the entire following suffix. The generator asserts Right
exists on every affected row, the traced prefix matches, and no reset appears
inside the horizon. It reconstructs all nine complete movies and records hashes.

There are nine explicit entries, eight changed, plus two automatic harness
controls. The observer repeats the same nine inputs and two controls through8000;
it adds no candidate or horizon. Both workers restore complete native states,
check branch RAM/frame counters and repeat the inherited continuation. The
wrapper also requires all ten harness/observer terminal RAM snapshots to match.

`evidence/prefix.csv` is a 17-row extract of existing FCEUX evidence, with37
normalized RAM fields over6758–6774. `source-evidence.json` pins its trace,
validation, aliases and the later native parent probe. The observer checks
the16 post-branch inherited samples (592 values), independently computes the
correct8-1 target frame from its trace and compares it with each harness result.
The inherited target must reproduce7933. The early trace and later parent probe
are existing evidence; neither is a new E042 trial.

## Score and follow through

At6843 compare X, camera separation, signed speed and viable contact geometry
against the inherited parent: X558.9375, camera426, separation132.9375, speed40,
groundedY112. Retain strict fractional Pareto gains in comparable geometry and
distinct useful contact states separately. A positive early state is not rejected
just because the inherited suffix fails; it can earn a separately committed
finite repair. The tested family itself contains no repair or contact retiming.

The harness target is correct playable8-1: world7, level0, mode1, task3, engine8,
area type1, pointer48 and entrance0. Score first target before7933, not just an
earlier local collision or pipe entry. Any actual earlier correct transition
earns full-route completion and independent original-start FCEUX/timing, with
the calibrated displayed finish scored against17868. No gain is claimed here.

Stop after the nine entries and unchanged observation. Neither a broad phase
grid, modified clip, recovery hop nor longer horizon is silently included.
The parked late-roof investigation remains outside this early-contact task.

## Reproduction after review, commit and GO

```sh
python3 experiments/E042-top-clip-force-phase/generate.py
python3 experiments/E042-top-clip-force-phase/check_definition.py
python3 scripts/try_inputs.py --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 --config experiments/E042-top-clip-force-phase/config.json --out local/experiments/E042/pilot-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/observe.py --run local/experiments/E042/pilot-001 --out local/experiments/E042/pilot-observed-001
```

Full trial dumps and movies stay under ignored `local/experiments/E042/`.
Root owns git, generated progress, independent FCEUX and promotion.

## Completed native entry count

The completed families contain **1,763 explicit entries**: nine force-pilot
entries, four first-ledge repairs, four second-ledge repairs, eight earlier
launches, eight delayed-braking launches and1,730 pipe-brake entries. The first
height arm's six changed launches meet an upward interruption at6780/Y140 and
produce no useful foothold. Its13,005 historical values and nine terminal RAM
pairs match; see [height/evidence/summary.json](height/evidence/summary.json).

The delayed-braking arm clears that overhead contact. Holds12/13 land directly
atY112 on6790/6791 with raw speed34 or32/33. Four retained states reach6843
9.5625–10.125px farther forward, with20.125–20.875px less camera separation.
Original-start FCEUX confirms the k6/hold12 empty overhead probe and direct
landing:4,335 watched values and two complete RAM snapshots match. Its6843
state isX569.0625/camera457/speed40/Y112, separation112.0625. This is a verified
local mechanism and a useful changed state; the needed camera separation and
correct route remain unresolved. See
[evidence/verification-direct.json](evidence/verification-direct.json).

The pipe family repairs the smaller k1/k2 leads into12 correct routes, all
entering7163 with camera1216/saved scroll0, reaching the correct warp7238 and
playable8-1 at7933. All552 earlier source-pipe entries select the wrong area.
The19 frozen pins match despite dirty source provenance. The unchanged
observer verifies1,020 historical values,181,764 full noop/anchor values,
1,328,640 coast-geometry values and1,732 terminal RAM/target pairs. Two full
restored ties are retained under`pipe/candidates/`; the bounds and compact
results are in [pipe/evidence/summary.json](pipe/evidence/summary.json).

E042 remains active for the direct-landing recovery. No earlier next-section
arrival or full-run improvement has been established. The completed pipe
family earns no suffix-shift allocation.
