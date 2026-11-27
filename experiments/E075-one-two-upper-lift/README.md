# E075 · Reach the 1-2 roof from the upper lift

Parent R000 finishes at 17,868 displayed frames. The aim is to bypass 1-2's
exit obstruction by crossing its roof, then reach the regular World 4 pipe
early enough to start 4-1 on 3960. R000 enters that pipe on 3766 and starts
4-1 on 3981. The earlier pipe target is 3758 under the existing E011 load
phase. Measure the actual playable start for every repaired continuation.

## Route and first search

R000 crosses the first lift gap low, uses the lower member of the second lift
pair, and crosses X2688 on 3594 during the exit clip. E027 reaches the roof
after a ride on the lower member, with its earliest X2688 crossing on 3710.
E064's archived minimum-A movie supports Mario at Y96 near X2310 on the brick
floor above R000's route. Those observations suggest taking the upper member
of the second lift pair without waiting for the lower member to rise.

The verified map shows the first gap at X2208–2319 and bricks across
X2320–2415 at Y128. R000 grounds on the last stair at frame 3371
(X2177.9375, Y112, raw X speed 40), and again on the descending first lift on
3405 (X2262.9375, Y164, raw speed 40). Its one-frame A press at 3406 reaches
Y135 and travels below the brick floor. A sustained running jump can clear the
left side of the bricks if it rises before the side probe enters X2320. A
fresh jump from grounded Y96 could then intersect the ascending upper lift
at X2476, which R000 samples at Y68 on 3491. Platform positioning subtracts
32 pixels from the lift's Y and zeroes vertical speed and force. A clean upper
landing would put a second running jump within reach of the roof at Y0.
These are route hypotheses; the code does not establish the transfers.

Use an exact R000 prefix through 3371. Try a fresh A press on 3372–3380 with
holds of 20, 24, 28, 32, 36, 40, 48 or 56, or on 3406–3408 with each even
hold from 16 through 48. Preserve the original rows until the selected jump
and hold Right+B from that jump through 3470. Count 123 changed histories and
two baseline controls. Maximal native budget is 15,746 frame updates including
prefix and restored/direct control accounting. The first horizon is 3470.
Score genuine grounded Y96 on the brick floor at X2308–2407, along with X
speed, contact frame, and position. There are no downstream timing claims from
this short search. Any later transfer or return family will use a separate
finite definition and a selected original-start movie. Use pinned FCEUX for
any promising crossing or improved result.

See `PlayerPhysicsSub`, `JumpSwimSub`, `SmallPlatformCollision`, and
`PositionPlayerOnVPlat` in the pinned `prg.asm`. The source and observed
starting states are pinned in [definition.json](definition.json).

```sh
python3 experiments/E075-one-two-upper-lift/approach.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/approach.json \
  --out local/experiments/E075/approach-001
```

Keep generated configs, exhaustive observations and unselected movies in
ignored `local/experiments/E075/`.

## High-brick support and upper-lift transfer

The native search completed all 124 logical episodes and its restored
control. Forty-four changed histories grounded at Y96 with raw speed40.
The [late-stair running jump](candidates/high-bricks.fm2) reaches support on
3424 at X2310.4375, and the [first-lift jump](candidates/first-lift-bricks.fm2)
reaches it on 3436 at X2340.4375. Both are on the same full-speed horizontal
line as R000. The original later rows following the diagnostic horizon are
inherited and have yet to be evaluated.

Use the stair route through 3440. Its selected movie is grounded at Y96,
X2350.4375 and raw speed40. The second lift pair is already present. Test a
fresh long jump from the bricks on 3441–3467, holding A for 12–34 frames.
For each of the 621 histories keep Right+B through 3510. Budget 47,050 native
updates including the prefix and two controls. Record Y0–63 grounded on
slot1 at X2458–2518 and require Mario to be 32 pixels above the ascending
platform in the saved full RAM. The analogous lower-member support in R000
is Y164 on 3491. A useful higher state must survive to a new takeoff.

```sh
python3 experiments/E075-one-two-upper-lift/transfer.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/transfer.json \
  --movie experiments/E075-one-two-upper-lift/candidates/high-bricks.fm2 \
  --out local/experiments/E075/transfer-001
```

The upper lift transfer completed all 622 logical episodes and its restored
control. The milestone masked the slot's contact value as 0. Pinned code stores
the supporting slot index, which is 1 here. The unfiltered full-RAM trace
shows 356 histories with contact value 1, live lift slot1, grounded Mario,
zero vertical speed, and a 32-pixel separation above the lift. The selected
[upper-lift route](candidates/upper-lift.fm2) first meets those conditions on
3486 at X2465.4375/Y40/raw40. It remains on the lift through at least 3505
(X2512.9375/Y23/raw40). Its X matches R000 on these frames. At 3491 it is
128 pixels above R000, which rides the other lift member at Y164.

## Roof jump and upper-lift run-off

Use the upper-lift movie through 3486. There are 154 jumps from this ride:
takeoff 3487–3508, each with an A hold of 8, 12, 16, 20, 24, 28, or 32 frames.
The run-off uses uninterrupted Right+B after that prefix. Every trial uses
Right+B through 3595 outside its selected A hold. The run-off is a deliberate
continuation and differs from the inherited parent after 3510. Budget 20,599
native updates for 155 changed histories and two controls. Observe the first
roof support, X2688 crossing, any grounded X2560–2655/Y128 support after the
run-off, and horizontal speed or collision at the exit wall.

Loaded row32 continues through X2991. On the full-speed line, the first
ordinary run-off with neither foot on that roof is at X≥2989, no earlier than
3696. Grant instantaneous walking-cap left speed from the next update and
vertical fall of 4.5 pixels per frame. Even granting immediate running speed
once any pipe could support Mario at Y128, the remaining 62 updates by 3758
move left at most 29 × 1.5 + 33 × 2.5 = 126 pixels. The World 4 pipe needs
X≤2860.9375 with both foot probes inside its mouth. This bound is conditional
on an ordinary rightward run-off and subsequent airborne reversal. A separate
earlier drop, a changed collision interaction, or a faster low route could
change the gate.

```sh
python3 experiments/E075-one-two-upper-lift/departure.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/departure.json \
  --movie experiments/E075-one-two-upper-lift/candidates/upper-lift.fm2 \
  --out local/experiments/E075/departure-001
```

All 156 native episodes and the restored control completed. Of the tested
departures, 119 land on the roof and cross X2688 at 3576. Five first reach
grounded Y0 on 3526 at X2565.4375 with raw speed40. The selected
[roof route](candidates/early-roof.fm2) crosses at X2690.4375 on 3576,
18 frames ahead of R000 at the X threshold. The novel
[run-off](candidates/upper-runoff.fm2) instead reaches grounded Y128 at
X2600.4375 on 3540. R000 obtains that height on 3548 with X2620.4375.

## One-jump exit approach

The lower run-off lets Mario launch directly from the chamber floor eight
frames earlier. Test whether one long or short jump can give a more useful
first contact than the pipe-top hop and the second jump used in R000.
Use the run-off movie through 3540. Try every takeoff on 3541–3558 with an
A hold of 1–28, maintaining Right+B through 3596. Score first obstruction
contact, grounded Y64 near the seam, forward exit crossing, horizontal raw
speed, and camera X. There are 504 changed histories and two controls, with
31,876 native updates allowed. The family contains no repeated ejection
inputs. A more favorable contact must appear before defining a repaired
warp and next-section continuation.

Replay the roof candidate from power-on in pinned FCEUX through 3595.
Compare the overlapping native player, camera, engine, and input bytes,
including first grounded roof contact and the earlier X2688 crossing.

```sh
python3 experiments/E075-one-two-upper-lift/low.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/low.json \
  --movie experiments/E075-one-two-upper-lift/candidates/upper-runoff.fm2 \
  --out local/experiments/E075/low-001
python3 scripts/measure_timing.py --limit 3595 \
  --movie experiments/E075-one-two-upper-lift/candidates/early-roof.fm2 \
  --out local/experiments/E075/early-roof-fceux-001
```

All 505 native episodes and the restored control completed. The direct jump
grid produced 415 qualifying speed-zero collisions and no grounded Y64 or
X2688 crossing through 3596. Many direct trajectories first hit at 3570,
when the right side probe reaches the wall and the feet are still a pixel
short. Some are already descending at Y60–64. The roof candidate separately
replays from power-on in pinned FCEUX through 3595.

## Test a feet-first seam contact on the new low path

Move the initial wall overlap one frame later. At uninterrupted speed the
low route reaches X2675.4375 on 3570, so the collision sample at X+13 reaches
2688 a frame before the right foot at X+12. A brief Left input can shift the
previous sample left of X2675, then cross both thresholds in a single update.
For a descending jump near Y64, the `LandPlyr` branch can then snap to grounded
Y64 before the side collision. This could shorten R000's contact sequence by
using the low path's different descent. The side collision may still eject
Mario out of the wall and erase the benefit.

Use the run-off movie through 3540. Keep twelve fixed direct-jump timings
from the first grid, each recorded near the right height while descending
at 3570. Apply Left+B beginning on 3563–3568 for 3, 4, or 5 updates, keeping
A where it overlaps the original jump hold. For each of the resulting 216
approaches, either resume Right+B immediately, or press Left+Right on 3572
and stay neutral until Right+B resumes on 3577 or 3582. Continue through 3635.
The 648 trials cover 624 distinct histories. Two resume choices override the
last frame of the longest, latest brake, yielding 24 repeated trials. Include
the two controls for a native budget of 65,290 updates. Compare the first
contact, grounded Y64, and surviving X and camera
progress at 3635 to R000. If a state can support a faster arrival, score an
actual entry through playable 4-1 under a separate finite continuation.

```sh
python3 experiments/E075-one-two-upper-lift/seam.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/seam.json \
  --movie experiments/E075-one-two-upper-lift/candidates/upper-runoff.fm2 \
  --out local/experiments/E075/seam-001
```

The seam test completed all 649 logical episodes and its restored control.
There were 498 grounded Y64 events and no X2688 crossing. One selected contact
reaches X2676.4375/Y64 on 3571, seven frames earlier than R000 first grounds at
that height. It is 4.875 pixels farther left than R000's later first support.
The next neutral update after one Left+Right pulse brings Mario back outside
the wall. The earlier landing by itself provides too little overlap to begin
the existing rebound sequence.

## One rebound from a near-apex wall contact

The measured early landing loses the invalid-foot ejections before it can
move Mario far enough inside the wall. The prior direct jump grid also has
alternate arcs at Y53–57 near the apex during first contact. Use that height
and the measured three-frame Left+B shift from 3563 to get both probes inside
together, then preserve R000's left-facing ejection on 3572. The wrong-height
foot branch can now move Mario farther into the wall before grounding. Enough
inward travel could let one short rebound replace R000's two.

For twelve fixed new jump holds from the direct grid, use the same run-off
prefix through 3540 and exactly Left+B on 3563–3565. Hold A as scheduled on
the jump, including any overlap with those Left+B rows. Preserve neither A
nor B on the single Left+Right row 3572. For each seed, use one A-only
rebound on 3577–3582, followed 3, 4, or 5 frames later by four Left+Right
updates and then Right+B. Intermediate rows from 3573 are neutral. Evaluate
216 histories and two controls through 3635, with at most 24,250 native
updates. Score grounded Y64, accepted rebound, exit crossing and surviving
camera separation. A qualifying continuation needs an actual pipe and
playable 4-1 measurement.

```sh
python3 experiments/E075-one-two-upper-lift/rebound.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/rebound.json \
  --movie experiments/E075-one-two-upper-lift/candidates/upper-runoff.fm2 \
  --out local/experiments/E075/rebound-001
```

All 217 logical episodes and the restored control completed. The single
rebound test produced 198 grounded Y64 events and zero X2688 crossings by
3635. The farthest reaches X2674.9375 with camera2563 and raw speed4 at
that cutoff. R000 is at X2757.4375 with camera2629 and raw speed40.

## Measure the roof return to the correct warp pipe

Use the verified roof movie through 3595, then Right+B followed by Left or
Left+B starting on each frame from 3694 through 3704. Keep the return mask
through 3830. Test exactly 22 changed histories with two controls and at most
9,235 native updates. A return alignment needs warp control4, grounded Y128,
and X2852–2860 at the seam between the two mouth tiles of the World 4 pipe.
Because pipe entry requires a dedicated Down input, select the earliest
viable aligned history and time a separate Down continuation in pinned FCEUX.
The measured section score is the first playable 4-1 frame.

```sh
python3 experiments/E075-one-two-upper-lift/return_to_pipe.py
python3 scripts/try_inputs_v3.py --config local/experiments/E075/generated/return.json \
  --movie experiments/E075-one-two-upper-lift/candidates/early-roof.fm2 \
  --out local/experiments/E075/return-001
```

All 23 native episodes and the restored control completed. Every changed
history left the roof on 3696. None reached the left pipe alignment by 3830.
The [selected return](candidates/roof-return.fm2) descends east of the right
pipe, reaches falling Y128 at X3006.125 on 3732 and hits the pipe's side on
3734. It is on the floor at X3006.3125/Y176 at the 3758 entry deadline.
Control4 is already active throughout these contacts. The planned Down
continuation has no aligned seed. Replay the selected blocked return to
verify how this tested route misses the warp deadline.

```sh
python3 scripts/measure_timing.py --limit 3830 \
  --movie experiments/E075-one-two-upper-lift/candidates/roof-return.fm2 \
  --out local/experiments/E075/roof-return-fceux-001
```

## Result

Pinned FCEUX reproduces the new roof crossing and blocked return from the
original start. It matches 19 shared fields across all 193 compared frames
in the two replay windows. [Evidence](evidence.json) records the positions,
native bounds, replay hashes, and timing gates. Reproduce it from the ignored
local logs with the catalog command.

```sh
python3 experiments/E075-one-two-upper-lift/catalog.py
```

The seven batches total 2,289 changed trial entries, including the 24
repetitions in the feet-first batch. The roof crossing is a verified local
gain of 18 frames. The ordinary descent and return miss the earlier pipe
deadline. The tested low approaches reach the seam earlier and fail to exit
the wall. No tested movie starts 4-1 early, so this experiment makes no
full-run timing claim. R000 remains the project best at 17,868 displayed
frames. A further route would need a different drop or a way to preserve
inward motion at the low wall contact.
