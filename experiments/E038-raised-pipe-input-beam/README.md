# E038 — Search the raised-pipe approach and contact sequence jointly

## Outcome

**No earlier correct room was found.** The committed search ran once as
`local/experiments/E038/approach-001`: 925,728 adaptive expansions over 115 input
layers, with all 32 masks per retained state and total width at most 256. It
archived 414 unique generated entry states: 168 at frame 16184 and 246 at 16185.
Every archived entry had the expected destination pointer101/entrance12.

The defined selection continued 64 entries for 15,103 frames in total. The 63
selected entries at 16184 reached correct next-room control at 16354, tying
R000; the one selected 16185 entry reached it at 16355. All 63 ties had exactly
the same 2048-byte RAM as the direct R000 control at frame 16420. The six anchor
control/repeat continuations also passed their full-RAM and frame-counter checks.
The remaining 350 entry histories are archived and recoverable, but were not
continued. There was no conditional expansion or full-run promotion.

The closest contact reproduced the existing gap. Among archived generated
grounded Y64 states at 16183, the furthest state with Down held reached
X2435.9375, still 1/16 px below the pipe-entry interval. The original protected
E017 near-miss input prefix through 16183 is among those states; this is not a
claim that the complete exported movies are identical. Without Down, X2436.0625 was
reachable, but that position cannot be substituted for the Down case: input
filtering changes the horizontal update. Grounded Down plus Left/Right also
clears the internal Up/Down bits, so a raw Down-containing mask need not request
pipe entry. The cited protected near-miss uses Down alone. The search generated no engine3 entry
before 16184. Its score reaching zero at 16183 therefore does not mean an early
pipe entry.

`candidates/position-surplus-tie.fm2` retains a changed, original-start example:
replace LR with R at 16179, LR with R+B at 16181, and neutral with R at 16182.
It enters at X2437.4375 on frame 16184, versus R000's X2436.25 on that same
frame, yet reaches the same room at 16354 and converges to the same full RAM by
16420. Its 1.1875 px entry-position surplus is not a time saving. All other
inputs, reset history and controller 2 are inherited from R000.

No new original-start FCEUX replay was run for E038. This arm rediscovered the
previously measured contact limit and qualified no earlier room or new
mechanism for further verification. The selected movie and compact terminal
RAM hashes remain available for later checks; no full-run gain is claimed.

This closes only the declared finite beam. Its width, phase quotas, input
alphabet, RAM merging and physics buckets are heuristic and can discard useful
histories. In particular, terminal convergence is a RAM comparison at one
frame, not proof of full emulator-state equivalence or a verified final finish.
The broad joint approach found no new timing gate beyond the earlier fixed
families; it does not establish global optimality.

## Definition before execution

Parent R000, original-start movie SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Root reviewed and committed the complete pinned definition as `bd9493b` before
giving GO. The following bounds describe that definition. Root owns git,
progress generation, independent FCEUX and record promotion. This arm does not
resume the parked roof investigation.

The required workflow, frame scoring, game-code/toolchain references,
acceleration notes and E006 hypotheses were read. This is a bounded native
controller-input search using full savestates, adapted from E037 because the
fixed-history harness does not choose adaptive one-frame branches. No RAM,
register, ROM, emulator or shared-tool edits are used.

## Concrete gap in the existing experiments

E007 tested many first/second jump times and holds while retaining the original
early directional/B schedule; its later repairs used four selected seeds and
named brake, walljump and LR phases. E017 prepared fractional force and repaired
facing for second jumps 16134/16135. Its exact tail model and E018's joint ground
model exhaust only their declared flat-ground prefixes and tails. E018's
upstream arm uses four selected approach histories and keeps walljump 16164.
E025 moves the paired first/second jumps earlier, but fixes first A hold 32 and
the facing preparation immediately before the second launch.

Those bounds leave joint earlier facing, A release, B/running timer, neutral
coasting and contact timing untested. For example, an earlier first hop can land
after 16131, but a second jump at 16132 does not also give a grounded facing
update on that same input: the jump selects the airborne routine first. A facing
state prepared before the first hop is a different possible setup. This is a
source-backed reason to search a joint prefix, not a claim that it works.

Existing observations also explain why X alone is inadequate:

- R000's wall contact at 16163 leaves X2419.1875/Y96, speed 0 but cached speed
  38 and force 248. The fresh jump uses the cached high-speed arc.
- Avoiding the next ejection once gained 0.9375 px but changed movement direction
  and lost the subsequent acceleration advantage.
- E018's longer walljump holds 3–8 all still have Y72 at 16168. Small Mario's
  side probe adds 24, so Y71 is the boundary for avoiding tile row 96 at that
  instant. A later extra pixel of height misses the collision's timing.
- The best measured Down entry at 16183 reaches X2435.9375, 1/16 px below the
  entry interval. Grounded Down+Right is filtered, so an unpressed-Down X value
  cannot be substituted for actual entry behavior.

Source anchors in verified `prg.asm`: input filtering/jump dispatch 4357–4398
and 4910–5048; ground/air facing 4735–4802; foot landing and same-frame pipe
handling 11180–11235; pipe foot checks 11497–11513; side ejection 11547–11589;
probe adders 12295–12308. E025's already-loaded visit-15 columns 152/153 place
pipe tops `$10/$11` at X2432/2448 and Y96. Feet at X+3/X+12 require integer
Mario X2436–2444; successful landing aligns player Y64. These samples and code
facts motivate a target interval, not a restriction that excludes another actual
pipe route reaching the same correct room sooner.

## Exact adaptive bounds and controls

`plan.json` fixes a common branch after 16070 and adaptive inputs 16071–16185
inclusive: 115 layers. Every retained active state tries all 32 masks over
R/L/Down/B/A (native/FM2 bits 128/64/32/2/1), preserving opposite directions.
No Up, Start or Select is added. Both controllers are assigned every frame;
controller 2, reset history, headers and all unedited rows remain inherited.

Width is **256**, including all protected paths. Maximum adaptive expansions
are **115 × 256 × 32 = 942,080**. No additional pass, width change, ranking change
or conditional input family is authorized. Separate selected entry continuations
are capped at 64 and 22,336 frame advances in total; see below.

The three protected source movies are R000, E017's `pipe-one-sixteenth-short.fm2`
and E018's `higher-arc-near-miss.fm2`. Their exact paths/hashes are pinned in the
plan. The driver requires byte-identical controller/reset history through 16070,
unchanged commands/controller 2 afterward, and no reset inside the evaluated
window. All begin at the same complete saved branch state. Each source receives
one direct continuation through 16420 and one unchanged repeat, checking every
frame's 2048-byte RAM and emulator counter. These six controls are counted
separately from adaptive expansions and selected entry continuations.

Protected snapshots are valid controller-derived original-start states, held
by live references. Protect only eligible prefixes at the current layer. Once
an anchor has entered engine 3 it cannot be inserted back into the active beam.
They are never future snapshots inserted at an earlier frame. If several source
movies share the exact input prefix, protect that path once. Protected paths may
share a physics bucket but still consume the total width; no extra hidden states.

Every child restores its parent's complete emulator savestate. The first child
also checks all RAM; every child checks the counter and receives both controller
masks. Unique 2 KiB RAM snapshots are merged within each generated layer before
selection. This is explicitly a heuristic merge: equal RAM is not proof of equal
full emulator state. Controls do not replace independent playback verification.

## Goal score and phase quotas

Let `d(x)` be distance to the exact interval `[2436, 2445−1/256]` in pixels. Rank
by `−d(X) − 0.5·d(X + 3·signed_speed/16) − 0.5·abs(Y−64)`, larger first. Break ties
by smaller `d(X)`, greater cached absolute speed, then lexicographic raw input
history. The three-frame extrapolation and vertical weight are ranking choices,
not admissible timing bounds. Distance increases again after passing the pipe;
overshooting X is not rewarded as progress.

Reserve up to **24 states in each of eight phases**, counting already-selected
protected paths toward their phase, then fill remaining capacity by the same
global ranking. Protected paths are inserted first; capacity never exceeds 256.
Use at most one node per exact selected physics bucket except protected anchors.
Phase predicates, in order, are:

| Phase | Predicate |
| --- | --- |
| 1 | X<2400 and grounded |
| 2 | X<2400, airborne, signed vertical speed<0 |
| 3 | X<2400, airborne, signed vertical speed>=0 |
| 4 | 2400<=X<2436 and grounded |
| 5 | 2400<=X<2436, airborne, Y>=72 |
| 6 | 2400<=X<2436, airborne, Y<=71 |
| 7 | 2436<=X<2445, any active movement state |
| 8 | X>=2445, any active movement state |

The bucket retains exact X/page/fraction, Y/high byte, both vertical fractions
and forces, vertical velocity, state, facing/moving, horizontal speed/force,
cached speed/friction/caps/running state, previous A/B and saved input, collision
bits and side timer, destination, parser/scroll state and camera separation.
No rounded Y or fraction bin is used. The complete address list is in the plan.
This retains contact classes better than X-only ranking but remains a finite
heuristic: phase quotas, width, eligibility and selected fields may prune useful
routes. No negative result may be called global optimality.

Active eligibility is world7/level3/mode1/task3/engine8/castle type3/Y-high1,
excluding the complete correct-room predicate. Pipe entries are terminal events,
not failures of active eligibility. Archive every unique generated entry with
its full prefix, RAM snapshot and movement/destination fields before selection.
Also archive generated wall-grounding, Y<=71 clearance, alignment and local
position-lead representatives in `useful.csv`, even when pruned from the beam.

## Actual entry continuations and final score

All generated engine-3 castle states are archived in `entries.csv`, even with
unexpected destination metadata or poor local X. For each distinct
`(entry frame, pointer, entrance)` group retain its best representative. Sort
representatives by expected pointer101/entrance12 first, earlier frame second,
smaller absolute X-to-camera offset third, and lexicographic masks last. Select
the first 64 groups if more exist. If fewer exist, fill remaining slots from
other entries in that same deterministic ordering. The online implementation
holds the best 64 group representatives and best 64 overall; all excluded input
prefixes remain archived and recoverable by `export_entry.py` without emulation.

Restore each selected entry's full state and run the unchanged R000 suffix
through **16420**, checking every frame for the complete correct-room predicate:
world7/level3/mode1/task3/engine8/type3/pointer101/entrance12/player-page12.
Entry globals alone can already match in the old room and are not readiness.
The earliest possible selected frame is 16071, so this stage costs at most
`64 × (16420−16071) = 22,336` frame advances. Selected repeats of an anchor still
count toward 64; no uncounted automatic repair is added.

Primary success is **correct next-room control before 16354**. Engine3 before
16184, changed height, cached speed, or fractional position are diagnostics.
Notify root on an earlier correct room; it earns a separately defined full-run
repair and original-start FCEUX timing check. Water readiness16719 and displayed
finish17868 remain downstream benchmarks. Earlier entry alone is not a record.

Retain a full original-start FM2 for the best goal-scored prefix in each layer,
the best 32 final active prefixes, and every selected entry prefix, deduplicated
by complete mask history. Their suffix returns to R000 at the next input row;
movie export adds no gameplay simulation. All other archived entry masks can
be reconstructed later without repeating the search. Candidate hashes, expansion
counts, continuation selection/outcomes and control results are retained locally.
Only selected movies and compact meaningful evidence enter git.

## Definition and reproduction

`definition.json` pins the plan, worker, driver/exporter, imports, native runner,
toolchain and relevant source/evidence files. The driver validates all pins
before execution, records git provenance and output hashes, and preserves failed
or partial status on any exception. The pinned original-start control-room time
must reproduce before interpreting a changed entry.

```sh
python3 experiments/E038-raised-pipe-input-beam/search.py --check
# After root's definition commit and GO only:
python3 experiments/E038-raised-pipe-input-beam/search.py --out local/experiments/E038/approach-001
```

All raw search logs, candidates and savestate-backed runtime work remain in
ignored `local/experiments/E038/`. `catalog.py` checks compact evidence against
that complete local run, including archived input histories, exact entry
selection, exported movies, pinned source provenance and the stated contact
maxima. The original README hash is checked at the definition commit because
this file now includes findings.
