# E018: convert the 4-2 setup lead into an earlier 8-1

This arm follows [E017's approved next tests](../../E017-acceleration-physics/NEXT_TESTS.md),
with a **3,000 explicit-entry ceiling**, including no-ops, repeated horizons and
any continuation repairs. Only controller inputs change. Shared harness, ROM,
emulators and all earlier evidence remain unchanged. No trials may start until
the root commits the E018 plan and gives the execution signal.

The primary objective is the complete correct 8-1 readiness predicate before
**7933**, not earlier X, pipe entry or warp activation alone. The retained
retimed parent enters the final warp pipe at 7714 but loads the lives-screen
timer at 7770, missing the interval tick at 7767. With the same loading path,
phase and remaining setup cost, pipe entry by 7710 / timer load by 7766 predicts
8-1 at 7912. This is a conditional target, not an achieved record. See the
[measured gate](../../E017-acceleration-physics/verification/planning-timing.json).

## Pinned parents and score

`common.py` verifies these immutable parents before generating inputs:

| Parent | SHA256 |
| --- | --- |
| E017 `camera/candidates/coast-nine-frame-local.fm2` | `6550aed18e37b3edd61326edebd36cd5212c7ce662443a80a0624e4690020695` |
| E017 `camera/candidates/coast-nine-frame-retimed.fm2` | `d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d` |

The first parent has an independently verified 17,868-frame full-run tie; the
second has independently verified section timing. The 8-1 target requires
world 7, level 0, mode 1, task 3, engine 8, area type 1, pointer 48 and entrance 0.
Frames are consumed FM2 rows / after-frame counters, as in the existing harness.

## Initial finite families, defined before trials

1. **Missing force-class pilot: 2 entries.** `pilot.py`, original local parent,
   branch 7066, horizon 7109. Omit only Right at 7067, retaining A+B; add no-op.
   Existing evidence has capped speed 40, facing right and ordinary friction 228.
   Source arithmetic predicts force +28, with unchanged X/Y/camera through 7109,
   including speed 39/force 204 after the 7104 brake and 40/148 after the 7105
   jump. Compare every frame's position, height, camera, speed and relevant
   physics state, not just the endpoint. Do not expand unless the invariant holds.
2. **Previously untested 4-mod-8 class: 769 entries if the pilot passes.**
   `phase.py`, retimed parent, branch 7066, horizon 8000. Fixed 7067 omission ×
   32 coast lengths (0–31 starting 7110) × A holds 18/19 at 7105 × Left+B starts
   7152/7153 × LR+B at 7156/7157 × Down+B at 7161/7162/7163 held 2, plus no-op.
   Rebuild 7105–7145 as Right+B with the chosen A hold, then remove steering
   for the selected coast; this prevents the parent's existing coast from
   contaminating the new phase. Set 7146–7176 to B-only except those brake/LR/Down
   pulses. Preserve all other inputs, including the retimed warp-zone suffix.
   Observe the intended destination through entry, actual warp readiness and
   complete 8-1 readiness. An inherited suffix failure after a useful state is
   a repair candidate, not automatic rejection.
3. **Warp-zone roof edge and return: 295 entries.** `edge.py`, retimed parent,
   branch 7621, horizon 8000. LR at 7623–7628; Left begins 4–10 frames later;
   move the original return sequence beginning at LB 7663 earlier by 0–6 frames.
   Use RB before LR, neutral between LR and Left, then Left through `b-4`,
   neutral `b-3..b-1`, LB at `b`, where `b=7663-shift`. Keep R at `b+1`, LA at
   `b+2..b+4`, L at `b+5..b+9`, neutral `b+10..b+25`, LB at `b+26`, L at `b+27`,
   A at `b+28..b+30`, then neutral. Down-only 7702–7714 overrides the final neutral
   period. This is 6 × 7 × 7 plus no-op. The nominal original timing is asserted
   to match the parent's inputs through 7701, including its three pre-boost
   neutral frames. Require real grounding before the running boost; retain
   useful earlier landings and force/facing states even if a later hop fails.

The first three families total 1,066 explicit entries. Stop breadth immediately
if an earlier correct 8-1 transition appears; root will verify it in pinned
FCEUX and prioritize full continuation repair.

## Conditional follow-up bounds

- At most four useful surviving edge states: 19 force preparations (Right on
  the first 0–18 frames beginning 7544, preserving A) × return-hop A hold 1–4 ×
  final-hop start −1/0/+1, plus no-op for each parent: at most **916 entries**.
  Verify capped motion before treating these as position-invariant phases.
- Up to three earlier correct wrong-warp arrivals × three useful warp-zone
  continuations × final-hop offset −1/0/+1, plus three parent controls:
  at most **30 entries**. Align continuations by actual warp readiness and
  recheck interval phase; preserve complete input histories.
- The resulting 2,012 entries leave **988 only for a separately written finite
  continuation repair supported by a measured lead**. Define exact parents,
  generators and bounds before that work. This is a ceiling, not a quota.

Retain temporarily slower but distinct acceleration force, facing, camera,
vertical phase and destination states when a plausible later payoff exists.
None of these diagnostics alone counts as an improvement. Do not repeat the
old 0-mod-8 phase grid or the uniform warp-zone shifts 1–12.

## Execution and evidence

Generators only write JSON configs; they do not start emulators. Each takes
`--out NEW.json`. Pass `--movie` explicitly to the unchanged `scripts/try_inputs.py`:
use the original local parent for the pilot and the retimed parent for phase/edge.
Keep runs under ignored `local/experiments/E018/camera-*`. Exact config counts,
no-op/restored-baseline checks, selected movie and tool hashes, and downstream
outcomes will be cataloged here after execution. Read-only observation replays
are distinct from new input entries. Root owns serialized FCEUX verification.
