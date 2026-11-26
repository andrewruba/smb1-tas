# Next tests after E017

Execution follow-up: [E018](../E018-transition-gains/README.md) ran this queue
within its bounds. No earlier correct transition was found; consult its results
and geometric limits before reusing the original plan below.

Planning snapshot after commit `7730c88ca13a5d51658ee5c8c90b9ae5fe7a31dc`.
This is a proposed queue, not an executed experiment. No new candidate inputs
were tested during this review. One existing retained movie was replayed with
the unchanged read-only observer to identify its transition timer gate.
Allocate the next E-number, pin parents, and commit its finite configs before
running any proposed family. Keep the shared harness unchanged.

## What we learned

| Finding | What it supports | What it does not establish |
| --- | --- | --- |
| Backward-facing hop reaches full speed six frames earlier in 4-2 | Facing and the speed-25 threshold can preserve doubled air acceleration | Every clip can use a hop; 1-2's ceiling defeats it |
| Capped movement can prepare force without changing position | Search reachable acceleration remainders as well as X/subpixels | A larger remainder always helps |
| Correct 4-2 warp arrives at 7238, nine frames ahead of R000 | A real local improvement; two beyond E008 | A full-run gain; both verified complete routes still finish at 17868 |
| Repaired 1-2 force route activates four frames earlier but enters six later | Earlier setup states can survive a repaired route | Faster activation guarantees a faster return or frame rule |
| Raised-pipe Down entry is 1/16 pixel short | A precise geometric target for a different approach state | One extra fraction anywhere will work; it can cause another wall collision |
| 59,616 ground-model cases remain short | Tested force seeds and final four masks are insufficient | Earlier grounded frames or airborne landing inputs are exhausted |

E017 counted 24,586 emulator entries. Its failed 757-entry 1-2 repair began from
an already-dead seed; retain it in history but never use it to reject surviving
turn setups. Check survival and the actual state transition before expanding a
repair. [Results](README.md), [mechanisms](../../docs/ACCELERATION.md).

## Measured 4-2 gate: a conditional four-frame target

The existing `camera/candidates/coast-nine-frame-retimed.fm2` now has an
original-start FCEUX section trace. [Timing report](verification/planning-timing.json)
and [checkpoints](verification/planning-timing-checkpoints.csv):

| Event | R000 | E017 retimed movie |
| --- | ---: | ---: |
| Final warp-pipe entry | 7723 | 7714 |
| Lives-screen timer loads 7 | 7779 | 7770 |
| First decrement of that timer | 7788 | 7788 |
| Playable 8-1 | 7933 | 7933 |

The useful prior tick is 7767. In the retimed trace it occurs while ScreenTimer
is still zero. NMI decrements timers before game logic, so loading on 7767 would
also miss it. **If the loading path, interval phase and remaining setup cost
stay the same**, load by 7766 means final pipe entry by **7710**, four frames
earlier than our current retained route. Catching that tick predicts playable
8-1 at **7912**, a 21-frame section gain. No input-reachable movie meeting this
target has been demonstrated, and it is not yet a full-run saving.

Do not substitute the historical author's two-frame margin for this measured
route. Nor is moving Down earlier enough: at 7713 Mario is X813, with both foot
samples in the right pipe tile. The existing route first splits the samples
across the two pipe tiles and lands at 7714, X810.5. At target frame 7710 the
current route is X820.5/Y112: it needs at least 7.5625 pixels more leftward
progress plus a suitable landing, unless gains are made earlier in the route.

Source anchors in the pinned `external/smb1-disassembly/src/prg.asm`:
NMI timer ordering 117–139; intermediate screen 947–969; timer reset 1210–1220;
foot/pipe checks 11497–11509. The report separates observed events from the
conditional prediction and pins the ROM, emulator, movie, observer and source.

## Recommended execution order

Start with the small mechanism tests, then spend the larger budget on states
that remain promising. **9,000 explicit entries maximum** for this proposed
round, including controls and repeated horizons. This is a ceiling, not a quota.
The ceilings below total 8,406, leaving 594 for a specifically defined
continuation repair. Read-only replay and any finite arithmetic enumeration are
reported separately. Every config stays within the unchanged 1,000-entry limit.

| Order | Test | Ceiling | Decisive score |
| --- | --- | ---: | --- |
| 1 | 8-4 airborne landing with Down+Right | 841 | Correct next room before 16354 |
| 2 | 4-2 missing force class, then warp-zone return geometry | 3,000 | Correct 8-1 before 7933; conditional target 7912 |
| 3 | 8-4 first four grounded frames | 4,101 | Same next-room gate; preserve useful landing states |
| 4 | Small E009 two-hop reversal test | 174 | Water before 16719 |
| Conditional | Couple earlier X with a proven useful walljump arc | 290 | Earlier room retained through later 8-4 |

If an earlier correct section is found, prioritize repairing and independently
verifying its full continuation before opening another broad family.

## 1. Enter the raised pipe on the landing frame

**New hypothesis.** Grounded Down+Right clears both directional fields before
movement. If the frame starts airborne, this filter is skipped. Landing calls
`HandlePipeEntry` before setting Player_State to grounded. A later landing with
Down+Right may therefore retain the acceleration that separates the successful
Right position X2436.0625 from the failed grounded Down position X2435.9375.
This code path is plausible, not yet demonstrated by a movie.

Use R000, branch after 16160, horizon 16420. Preserve the approach and baseline
horizontal recovery (including first Right at 16166). Independently overlay:

- Fresh walljump A at 16164, held 2–8 frames; preserve horizontal buttons.
- Switch to continuous RB at 16174–16181.
- Pulse D, RD or RBD on 16181–16185; that pulse overrides the switch on its frame.
  Clear inherited later Down and use neutral after the pulse through 16188.

7 × 8 × 5 × 3 = 840 plus a no-op: **841 entries**. Hold 2 includes matched
controls for the known near miss and valid 16184 entry. Longer immediate
walljump holds were absent from E003/E007/E017.

Observe state before input filtering, retained LR/UD after filtering, landing,
foot alignment and engine 3. Require airborne-before/landed-after on the same
entry frame to confirm this mechanism. Grounded RD is a negative control.
Then require the complete correct-room predicate and readiness before 16354.
One-frame-earlier entry may survive this internal pipe transition: the source
uses a 48-frame per-frame timer, and E007's one-frame-late pipe gave a one-frame-
late room. Earlier entry still needs direct measurement and a repaired full run.

Sources: `prg.asm:4382–4390`, `11221–11233`, `4495–4529`.
[Prior wall bounds](wall/README.md), [E007](../E007-raised-pipe-approach/README.md).

## 2. Find the remaining 4-2 time in genuinely untested states

Use the retained nine-frame prefix and retimed warp-zone movie as separately
hashed parents. Total **3,000 entries including controls and repair reserve**.

1. **Force-class pilot, 2 entries.** Omit only Right on 7067, preserving A+B;
   add a no-op. The existing trace has airborne speed 40 and ordinary friction
   228 there. Source arithmetic predicts force +28 and unchanged X/Y/camera
   through 7109, including the 7104 brake and 7105 jump. Verify this invariant
   before expanding; do not assume a free state change from the source alone.
2. **Other force class, 769 entries if the pilot passes.** Fixed omission × 32
   final coast lengths (0–31 starting 7110) × final-jump A holds 18/19 at 7105 ×
   Left+B starts 7152/7153 × LR+B at 7156/7157 × Down+B at 7161/7162/7163 held 2,
   plus no-op. Use the existing pipe-repair mask pattern for the other frames.
   This explores the missing 4-mod-8 force class, whereas E017's 32 phases were
   all 0-mod-8. Require correct destination throughout the pipe animation;
   score warp readiness and then the retimed complete 8-1 transition.
3. **Warp-zone edge and return, 295 entries.** Retimed parent, branch 7621,
   horizon 8000. LR at 7623–7628; Left starts 4–10 frames later; translate the
   existing return sequence beginning with LB7663 by 0–6 frames earlier.
   Use RB before LR and neutral between LR and Left. With translated LB frame
   `b = 7663 - shift`, use Left through `b-4`, neutral on `b-3` through `b-1`,
   then LB at `b`. Preserve relative return inputs; replace isolated final Down
   with Down-only 7702–7714. 6 × 7 × 7 plus no-op. Require actual grounding before
   the return boost. This changes edge departure and return together; E017 only
   translated the whole warp zone uniformly.
4. **Refine up to four useful surviving states, at most 916 entries.** Add Right
   during the first 0–18 frames starting 7544, preserving A; vary return-hop A
   hold 1–4 and final-hop start −1/0/+1 relative to that parent. Verify capped
   coasting before treating it as position invariant. 19 × 4 × 3 plus no-op per
   parent. Keep the inherited geometry and destination as observed constraints.
5. **Combine at most 30 entries.** Up to three earlier correct warp arrivals ×
   three useful warp-zone continuations × final-hop offset −1/0/+1, plus three
   parent controls. Align by measured warp readiness, preserving actual input
   histories. Recheck ScreenTimer and interval phase for every apparent crossing.

These explicit families total at most 2,012; **988 remain only for a written,
bounded continuation repair supported by a measured lead**. A smaller local gain
can be combined with another; do not declare success merely from earlier pipe
contact. A 21-frame earlier 8-1 changes later enemy/timer history, so retime and
verify the rest of the game rather than assuming the original suffix will sync.

## 3. Optimize early pipe-top acceleration

R000 after 16174 is grounded at X2423.125/Y64, speed 15, force 192, facing 2 and
moving 1. Independently enumerate N/L/R/LR/B/LB/RB/LRB on **16175–16178**.
Keep LR16179, RB16180–82 and Down16183, then neutral through 16188. Horizon16420.
8^4 = 4,096 tuples; split 900/900/900/900/496 with one no-op per batch:
**4,101 entries**. E017 covered independent masks only on 16179–16182; its
earlier switch grid did not cover alternating masks in these first four frames.

Retain distinct useful grounded 16178 states even when the fixed tail fails.
The existing experiment-local ground model may rank alternate last-four-frame
tails only for states inside its validated flat-ground/collision-free regime;
replay selected leaders as real inputs, charging every new candidate to the
594-entry shared repair reserve. These are trials, not free observer replays.
Do not assume the model is valid across
new collisions. Down combinations are a possible later small family, not an
excuse to expand this initial alphabet without evidence.

**Conditional upstream family, at most 290 entries.** Only if test 1 establishes
a useful landing arc: four real prefixes (R000, Right restore16162, first hop 16075,
and E017's `residue-o1-n15` input seed) × two retained walljump holds × RB switch
16178–16181 × entry16182–16184 × D/RD/RBD =288 plus two controls. Pin each prefix
movie and its complete input differences first. This couples X with useful Y.
A uniform X advance is dangerous: baseline16168 is X2418.9375/Y73, immediately
before the additional side collision observed in the faster restore variant.

## 4. A small two-hop test after the grounded reversal

[E009](../E009-grounded-turn/README.md) already used continuous Left+B before a
facing pulse. Simply adding that macro repeats its old strategy. Its fastest
return is still too slow to qualify for running speed at the old launch.
A distinct hypothesis uses a short extra hop to preserve fast walking
acceleration, then a grounded boost before the actual return hop.

Use E009's `fastest-grounded-water.fm2`, branch16512. At that point the observed
state is grounded, speed −2, force 96, RunningSpeed 40, camera 3345, destination 2/0.
A Right/LR skid reset might preserve the running flag while creating a facing
mismatch. A fresh Left+A could retain doubled walking acceleration416/256 in
air, still capped at 24. This is a source prediction with unresolved geometry.

- **27-entry mechanism screen:** prep16513/16514 × R/LR × next-frame LA held
  1/2/3/4/6/8, plus no-op, LB-only, and LA16514 held 2 without facing prep. Clear
  inherited A throughout 16513–16560; insert only the selected hop and use LB
  elsewhere in that window. Horizon16850.
- Retain at most three seeds that land alive on floorY128 by 16535, keep camera 3345
  and destination 2/0, have leftward speed at least24, and avoid side collision.
- **At most147 return entries:** after landing G, LB for1–4 frames, one R/LR prep,
  then LA held 4/6/8/10/12/16. Use Left through the later of hop+8 or last A, then
  Down-only through 16600. 48 tuples plus no-op per seed, horizon16850.

Require real grounded cached speed≥25 before the second jump, then cap 40 and
doubled 456 acceleration. Primary score is water readiness before 16719, followed
by calibrated full completion. **Stop at 174 entries** if neither gate is met;
do not automatically turn this small mechanism probe into another broad search.

## Work to defer

- The old final-four-frame wall grid and the same 46 force seeds: already covered
  by the validated finite model. The new early-ground and airborne cases differ.
- Uniform 4-2 suffix shifts 1–12 and the old 0-mod-8 pipe grids: already tested.
- Final-room startup, until a different reachable state is identified. E017's
  8,339 entries and 136 observed end-RAM classes found no better continuation.
  Those RAM classes are not complete emulator-state equivalence or a proof of
  global optimality. Area initialization clears ordinary inherited force.
- The 1-2 +2.5px ground seed: unresolved roof/plant repair and uncalibrated boundary
  margin make it lower priority. Preserve it; do not repeat dead-prefix repairs.
- Another broad Bullet Bill sweep without a new joint setup for slot availability,
  cooldown, Mario position and no-fireworks ending. E016's alternate no-fireworks
  route still trails R000 by 63 frames at 8-3.

## Shared decision rules

Use only controller-derived states, with opposing directions preserved. Separate
position fraction, acceleration remainder, cached speed, facing/moving, grounding,
camera/parser state and interval phase. Preserve full savestates; a diagnostic
RAM tuple is not complete state equivalence. Use restored/no-op and positive
controls, observe survival first, and archive hashes and exact generators.
Local X or acceleration is a diagnostic; intended next-room/level readiness is
the score. Verify any improved full movie from original start in pinned FCEUX,
using the calibrated displayed axe endpoint. Keep no-gain results and useful
states with clear limits. No shared harness expansion is needed for this queue.
