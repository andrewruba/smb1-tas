# E018: convert the 4-2 setup lead into an earlier 8-1

**Bounded result: no earlier correct 8-1 transition.** The arm stopped at
**1,982 explicit entries / 1,973 distinct exported movies / 7 harness runs**.
The new acceleration-force class is real and independently verified in FCEUX,
but the best correct final pipe remains **7714** and 8-1 remains **7933**.
The conditional four-frame gap therefore remains unchanged.

Earlier landings at 7660 and 7658 were followed through coupled force/hop
repairs. Their horizontal/threshold costs prevent the tested continuations
from reaching the earlier rule. Preserve these distinct states for an earlier
roof/drop strategy; ordinary post-landing timing polish cannot close their
remaining geometric gap. The 1,018 unused combination/repair entries were not
spent merely to fill the allocation.

[Run summary](run-summary.json), [all explicit entries](screening.csv),
[selected states](selected-checkpoints.csv), and
[independent force-pilot evidence](../verification/effects-validation.json).


This arm follows [E017's approved next tests](../../E017-acceleration-physics/NEXT_TESTS.md),
with a **3,000 explicit-entry ceiling**, including no-ops, repeated horizons and
any continuation repairs. Only controller inputs change. Shared harness, ROM,
emulators and all earlier evidence remain unchanged. The initial and conditional
plans were committed before their respective trials, as recorded below.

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

## First three completed families

Plan commit: `8388a937291765cef97c63e0c066e1fc19a29944`.

The two-entry pilot passes its 43-frame motion invariant: force changes by +28
modulo 256; all other fields recorded by the reused E017 observer match exactly.
Root's independent FCEUX replay also confirms the invariant, with the expected
raw saved-input difference on 7067. This is a real input-derived hidden-state
change, not a time saving by itself.

The 769-entry new-residue screen has eight changed correct warp arrivals at
7238, all still entering 8-1 at 7933. Together with the no-op, nine entries hit
the target; 760 miss by 8000. The eight successful changes all converge to the
baseline ending RAM hash after the area reset. All new phases have force
4 modulo 8 before braking. No earlier first warp was found in this bounded grid.

The 295-entry edge screen has two 7933 hits (no-op and nominal edge timing with
expanded Down); 293 miss the 8-1 target. Useful earlier landings nevertheless
exist at 7660 and 7658, versus baseline 7662. Their position, force, grounding
and running-threshold states differ, so they are retained for the planned
joint refinement rather than rejected from their immediate X alone.

`t7627-g6-s6` enters a pipe at 7709, but it is the middle physical pipe at
X875.625, low byte 107. Warp control 6 selects world 7 (stored world 6/pointer 51),
not 8-1. The desired pipe is 64 pixels left. This is not a one-frame destination
repair or an improvement; the diagnostic movie is retained to make that limit
explicit. All three runs pass no-op and restored-baseline controls.

## Conditional refinement, defined before its trials

The retained parents and SHA256 values are in `refine-parents.json`:

- `nominal`: the correct tied route, providing a force/geometry control.
- `early_two`: first landing 7660; the return qualifies for running speed but
  reaches only 39 before steering releases, then misses final alignment.
- `threshold_loss`: first landing 7660; the facing-preparation Right changes
  speed magnitude 25 to 24 before jumping, selecting the walking-air cap.
- `early_four`: first landing 7658; preserve this earlier vertical phase even
  though its current position and return threshold are worse. New force can
  change the edge/landing timing as well as the later acceleration remainder.

For each parent `refine.py --seed NAME` uses branch 7543 and horizon 8000.
Overlay Right on the first 0–18 frames beginning 7544 while preserving all
other buttons. Vary return-hop A hold 1–4 beginning at `b+2`, clearing A through
`b+9`; preserve horizontal input. Clear final-hop A at `b+27..b+32` and place
three A frames beginning `b+28+delta`, with delta −1/0/+1. Preserve horizontal
input, the three pre-boost neutral frames, all other route inputs and the
existing Down window. Here `b` is each parent's recorded boost frame.

This is 19 × 4 × 3 plus no-op = 229 per parent, **916 total**, bringing the arm
to 1,982 entries if all four complete. The zero-preparation/hold-3/zero-offset
anchor is asserted to reproduce each parent exactly. Generate and commit this
precise follow-up before trials. Observe capped motion, landing time, actual
speed threshold before jumping, complete destination and 8-1 timing; stop broad
search immediately on an earlier correct transition. The remaining 1,018
entries retain the approved combination/repair bounds.


## Final refinement result and stopping limit

Conditional plan commit: `41a178bf6c452a29cb9220a1abdb33b3c2dd6a3f`.
The four 229-entry batches complete the approved 916-entry refinement. The
nominal parent has 46 correct entries at final pipe 7714 / 8-1 7933, including
its no-op; its other 183 entries miss by 8000. Each earlier-landing parent has
229 misses. No correct final-pipe timing improves, and no frame rule is crossed.

The `early_two` force repair does retain full running speed. Its selected
`c1-h3-j0` movie lands at 7660, X942.0625, then reaches X823.375/Y125 at 7710.
It later lands too far right for the final pipe, and its Down window ends before
correct alignment. The other early parents lose the running-air threshold and
hit the middle pipe's side or descend to the lower floor. These are specific
continuation failures, not claims that their prior setup states are impossible.

There is also a useful limit on repairs confined to ordinary movement after
these landings. Even granting instantaneous full leftward speed, 50 frames from
7660 at X942.0625 can reach no farther left than X817.0625 at 7710. Correct pipe
foot alignment needs X below 813. The 7658 landing around X949 is similarly
still above X819 after 52 frames at full speed. These optimistic bounds already
miss the conditional gate; actual reacceleration costs more. They assume the
ordinary speed cap and no new collision displacement, and do not exclude a
different earlier roof/drop setup or a distinct clipping mechanism.

Root agreed to stop this arm at 1,982 entries. No combination family ran because
none of the tested first-half states improved warp readiness, and no extra
post-landing repair was justified by the bound. Retained candidate labels are
diagnostics, not record claims. In particular `early-middle-pipe.fm2` reaches
7-1, and `early-two-force-repaired.fm2` does not complete 8-1 within its horizon.

`catalog.py` reconstructs all seven configs exactly, verifies exported movie
hashes and configured no-op identities, validates observer manifests, checks
the 43-frame pilot invariant and all 32 new force values, and pins the unchanged
shared harness. Committed CSVs use LF endings. Full raw traces remain local.
