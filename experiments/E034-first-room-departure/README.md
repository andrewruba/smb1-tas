# E034 — Earlier running departure from the first 8-4 entrance

## Result: no gain within the defined family

All 99 entries completed after definition commit `9e6b46f`. None of the 97
changed startup policies put Mario ahead of R000 on any frame 15224–15320,
and none reached the correct second room by the 15980 horizon. The inherited
no-op and pipe-window control both retain the baseline second-room start at
15917. No conditional continuation was run; no whole-run saving is claimed.

The plain no-hop departure walks off the upper ledge on 15236. At 15251 it is
X61.4375/Y96, speed 21, still falling. The middle ledge ends at tile X63 and
the left foot probe is X+3: support requires X<61. It passes that contact limit
by 0.4375px, then lands on the lower step on 15257, four frames after R000.
Its first speed 40 occurs on 15275, twelve frames after R000. At 15263 it is
9.875px behind. The selected movie is a negative geometry witness, not a usable run.

Starting LR/RB alternation at 15236 also walks off on 15236 and misses the
middle ledge. Earlier alternation starts encounter low-speed skid behavior:
72 of the 96 delayed-hop entries accept a jump while still on the upper ledge.
Eighteen later land on the middle ledge, but the earliest is 15264, eleven frames
after the baseline's useful lower-step landing. An accepted jump or different
support height alone does not supply a timing gain.

### Why a small braking catch does not earn another branch

Consider a favorable hypothetical catch at Y96 on 15251. Grant X arbitrarily
close to 61, raw speed 24 instead of the measured plain-departure 21, immediate
access to the running cap, no further collision cost, and a raw speed increase
of 2 on every later frame. This exceeds the actual maximum friction of 456/256
raw speed units per frame. The next twelve raw speeds are bounded by
26, 28, 30, 32, 34, 36, 38, 40, 40, 40, 40, 40. Their integrated movement is
26.5px, so X at 15263 remains strictly below 87.5. R000 is already at 90.0625
with speed 40: the catch still trails by more than 2.5625px once both can
maintain the normal maximum. The first pipe needs a positive 2.4375px lead.

This bound concerns ordinary acceleration after this particular ledge contact,
without additional collision displacement. It does not establish global startup
optimality or rule out unrelated input histories. It explains why another small
catch-and-recovery grid was not justified by this evidence.

## Verification and retained evidence

The shared native harness ran 99 entries, including two configured controls,
plus two automatic baseline continuations. The unchanged E028 observer replayed
the same 99 histories plus two automatic controls, checking full-state
restoration and repeated baseline trace/RAM. Re-observations are not new input
trials. There are 99 distinct full movies; 98 differ from the parent and 97
change the startup. `catalog.py` checks every movie hash.

Root independently replayed the selected no-hop movie from its original start
in pinned FCEUX 2.8.0, NTSC, old PPU. All 72 native observer RAM fields agree on
every frame 15224–15305: 82 frames, 5,904 values, zero mismatches. This validates
the selected local witness; it is not an all-RAM, whole-run or calibrated finish
comparison and does not independently replay the other 98 entries in FCEUX.

- `evidence/summary.json`: counts, provenance, hashes, comparison and catch bound.
- `evidence/screening.csv`: all entries' next-room result, local lead, support
  and accepted-jump diagnostics.
- `evidence/checkpoints.csv`: baseline, no-hop, late alternation and a measured
  middle-ledge landing, including native late continuation states.
- `evidence/fceux-trace.csv`, `fceux-hooks.csv`, `fceux-validation.json`: compact
  selected original-start evidence and execution manifest.
- `candidates/ground-rb-no-hop.fm2`: exact selected negative witness.

Bulk logs, full hook RAM and unselected movies remain ignored under
`local/experiments/E034/`. Shared tools, ROM and emulator were unchanged.

## Hypothesis and evidence before trials

Parent R000 is the original-start 17,868-frame warps movie, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Read the project workflow, progress, frame rules, current trick setups, toolchain,
game code, acceleration reference, E006 hypotheses and harness guide before
forming this finite family. Root handles commits, catalog updates and independent
FCEUX; this experiment never changes shared tools, ROM or emulator.

The already-recorded original-start FCEUX baseline is
`local/experiments/E025/fresh-r000-001/trace.csv`. At 15223 Mario is grounded at
X40/Y80 with zero speed/force. R000 uses LR on 15224, a tiny hop on 15225, reaches walking
speed 24 at 15244, then lands at X70/Y112 on 15253. RB on 15254, Left on 15255 and a second
hop on 15256 reach speed 40 on 15263. Every later active X step through the first pipe
is 2.5px apart from the expected four-page maze loopback. Thus retiming only the
last jump or Down cannot manufacture the needed horizontal lead.

The first-room entrance has distinct geometry from E004/E017's final-room
startup. `L_CastleArea6` (`levels/objects.asm:89–92`) begins `$05,$32`, `$06,$33`,
`$07,$34`: three solid rows beginning at X0, at Y112/128/144 with lengths 3/4/5
tiles. They supply descending player support at Y80/96/112. In particular,
walking off the first ledge can encounter the intermediate Y96 ledge, which the
baseline first hop clears. This geometric decoding is a source fact; the exact
new grounded frame and affordable acceleration still require emulator evidence.

`X_Physics` (`prg.asm:4991–5048`) can select the running cap on ground with RB
while facing/moving state differ, doubling friction. `GetPlayerAnimSpeed`
(`5055–5085`) can instead clear speed below 11 during a mismatched-direction
skid. Ground movement changes facing after the physics selection. The proposed
ground departure and delayed LR/RB alternation aim to exploit these ordered
states on a different landing, not simply repeat the old final-room tiny-hop
grid. Parallel experiment E035 examines a related policy on final-room geometry;
its completed 254-entry family finds no leading prefix. That negative is relevant
but does not establish the intermediate step's timing in this distinct room.

Hypothesis: omitting the initial hop permits an earlier useful ground contact,
running-cap boost and later jump, leaving enough horizontal lead for an earlier
first-pipe entry. This is untested. Earlier falling, a higher speed byte, or a
dead inherited continuation alone is not a run-time gain.

## Exact 99-entry initial family

Branch after 15223; common horizon 15980. Parent inputs/reset/controller2 remain
unchanged except the explicit controller 1 windows below. Full-state native
restoration and no-op/direct-repeat checks are required. LR/UD masks remain
intact. All entries, controls and repeated histories count; no adaptive search.

- One inherited no-op.
- One pipe-window control: original startup, with Down added on 15740–15748.
  Original A/B and other bits are preserved. Those original rows have no
  horizontal input, so this is a dedicated Down opportunity without grounded
  Down+direction filtering.
- One plain ground departure: LR on 15224, RB on 15225–15305, no A in that window,
  plus the same Down window.
- 96 delayed-hop entries: LR on 15224; RB until a selected alternation start
 15230/15232/15234/15236. Then alternate LRB,RB beginning with LRB until
 a fresh RBA jump on one of 15240–15251 inclusive. Hold RBA for 1 or 4 frames,
 then RB through 15305. Add the same Down window 15740–15748. All prior A pulses
 in 15224–15305 are replaced by this definition. Original input resumes on 15306.

`generate.py` reconstructs the 99 exact movies and pins parent/config/movie
hashes. Initial ceiling 99; at most 128 separately defined continuation entries
may follow only a surviving useful state. A new family requires its own written
definition and root commit before execution. No further search is implicit.

## Scores and decisive gates

Observe support height and true grounding on the intermediate step, accepted
fresh jump, speed/force/facing/moving state and X at 15305/15320. Preserve useful
local leads even if later inherited jumps need finite repair. Compare against
the original complete state; do not merge states using X/speed tuples alone.

The first pipe requires left/right foot tiles `$10/$11`
(`prg.asm:11497–11512`). On R000's approach the first acceptable X is 276 after
loopback. At 15746 Mario is X273.5625/Y96, and at 15747 is 276.0625 and enters. A
one-frame earlier entry therefore needs at least 2.4375px extra progress at the
old 15746 frame under this normal contact geometry. A landing alone is not enough.
The maze loopback preserves normal motion and is not itself a time loss.

Primary score: correct second-room control before 15917, requiring world 7,
level 3, mode 1/task 3/engine 8, castle area 3, pointer 229, entrance 7, player page 7.
Record first engine 3 pipe contact and destination through the complete animation.
No universal 21-frame formula is assumed for this room transition. An actual
earlier room must be repaired through later room/water events and calibrated
displayed finish before 17868, replayed from original start in pinned FCEUX,
before any new record can be promoted.

If no earlier useful departure or affordable surviving lead appears, stop this
family and preserve the bounded negative. No claim of global startup optimality.

## Reproduction after root commit and GO

```sh
python3 experiments/E034-first-room-departure/generate.py
python3 scripts/try_inputs.py --config experiments/E034-first-room-departure/departure.json --out local/experiments/E034/departure-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E034/departure-001 --out local/experiments/E034/observed-001 --end 15980
```

Native/ROM and FCEUX are the pinned toolchain in `toolchain.json` and SETUP.md.
The unchanged E028 fixed-input observer is reused because the shared harness
does not record per-frame support height, facing, force and friction. It observes
the exact existing input histories, checks complete savestate restoration and
repeated baseline trace/RAM, and records its own driver/worker hashes. These
re-observations do not add changed movies or search entries.
Bulk logs and all unselected movies remain ignored under `local/experiments/E034/`.
The definition above is preserved as the pretrial scope. Completed results and
bounded conclusions appear at the start of this document.

Selected original-start replay and evidence checks:

```sh
python3 experiments/E034-first-room-departure/verify.py --movie experiments/E034-first-room-departure/candidates/ground-rb-no-hop.fm2 --out local/experiments/E034/fceux-ground-001 --start 15224 --end 15305
python3 experiments/E034-first-room-departure/catalog.py --write
python3 experiments/E034-first-room-departure/catalog.py
```

`catalog.py` only checks and summarizes existing artifacts. It does not run the
emulator or new trials.
