# E066 — Turn back from the top of the outbound 8-4 pipe

Parent R000 completes in 17,868 displayed frames. It clears the water-return
pipe heading right, drops to the lower floor, loads water destination 2/0 and
returns with a second jump onto that pipe. The return entry occurs on 16,549
and playable water starts on 16,719. This experiment tests a different route:
land on the pipe during the outward pass, then aim to turn in the air and
land back on it without using the lower floor.

## Initial landing screen

The loaded pipe occupies X3392–3423, with top Y112 and supported small Mario
Y80. The two foot probes at X+3 and X+12 allow support somewhere in integer
X3380–3420. Side probes can block lower arrivals and the Piranha Plant occupies
the middle during the relevant phase. A fresh A must follow actual ground
support and a release of A. These checks follow `CheckForJumping`,
`PlayerBGCollision` and `DoFootCheck` in the verified source.
[E039 prior trace and geometry](../E039-turnback-input-beam/README.md)

Start on R000 at the first floor landing after frame 16,449. Its position is
X3323.25/Y128 with horizontal speed40. Hold Right+B until the first jump.
Enumerate all first A starts on 16,450–16,462, A holds of 5–15 updates, and two
horizontal schedules from launch through 16,498. Right+B continues running
or Mario coasts with B alone. Releasing A selects the stronger falling force
once Mario has cleared the short minimum rise. The target is to hit the
pipe top on the downward pass with time and momentum left for a fresh launch.
There are 286 changed histories, one automatic baseline, one restoration
control, and at most 30,561 native updates including the original prefix.
No return repair or added gameplay beyond 16,498 is included in this screen.

Record the first live normal-control Y80 ground support at X3380–3420 and
at the far portion X3408–3420, through frame 16,494. Retain the entire
16,468–16,498 observation window for each history so a transient touch,
Piranha contact and durable support can be distinguished. E039's archived
useful rows include pipe clearance in this window but no grounded Y80
sample. Those logs do not represent every discarded state. This test
explicitly selects the separate pipe-launch route.

A suitable support state can justify a separately frozen outbound jump and
airborne-return test. Turnaround timing must include actual destination
selection, pipe entry and first comparable water control. Only a verified
original-start full replay into the calibrated display endpoint before
17,868 meets the timing goal.

```sh
python3 experiments/E066-pipe-top-turn/generate.py
python3 experiments/E066-pipe-top-turn/generate.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/landing.json --check
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/landing.json \
  --out local/experiments/E066/landing-001
```

## Initial findings and two bounded continuations

The defined landing screen completed 287 logical episodes and one restoration
control. The top-support predicate fired in 74 changed histories. The earliest
matches are frame 16,472, X3380.75/Y80, speed40, on the left lip. Running
directly across from there hits the plant. Four histories first reach far-lip
support at 16,488, X3420.75/Y80, speed40, and can clear the plant. The next
full-speed rightward step walks off the lip. These are new support geometries
within this project. [Native checkpoints](evidence-landing.json)

The continuation tests one measured representative of each lip. A fresh jump
from the left lip can clear the plant and reach the opposite side with
different height and facing. A short arc or a direct walk off the right lip
can change when Mario touches the lower floor and starts the leftward run.
One airborne turn alone cannot be expected to deliver maximum leftward
speed: once cached magnitude falls below25, the airborne movement path
selects walking cap24. The batch retains both airborne and short-hop/grounded
approaches so the complete comparisons include that tradeoff.

- **Left lip.** Consume `early-lip.fm2` through16,472. Launch on16,473,
  16,474 or16,475. The latter two use a Left+B facing setup on the
  immediately preceding grounded step. Hold A for1/5/8/16/32 updates.
- **Right lip.** Consume `far-lip.fm2` through16,488. Walk off or jump
  on16,489 with A held1/6/16/32 updates.
- Both families begin Left+B on16,489/92/95/98 or16,501. Independently
  omit the floor return jump or start it on16,528/31/34/36, inserting a
  Right preparation the previous update and holding A for6 updates.
  Apply Down-only on16,545–16,555. Gameplay after the defined edits uses
  each parent's inherited rows. Evaluate both complete routes through16,755.

Exactly375 left-lip and125 right-lip histories are defined. The two
automatic baselines and restored controls bring the total ceiling to
173,560 updates. For both parents, one original-start FCEUX observation
through16,556 checks the unmodified history's outgoing platform contact.
It does not verify changed return trials. No later adjustment is included.

```sh
python3 experiments/E066-pipe-top-turn/turn.py
python3 experiments/E066-pipe-top-turn/turn.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/early-turn.json \
  --movie experiments/E066-pipe-top-turn/candidates/early-lip.fm2 \
  --out local/experiments/E066/early-turn-001
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/far-turn.json \
  --movie experiments/E066-pipe-top-turn/candidates/far-lip.fm2 \
  --out local/experiments/E066/far-turn-001
python3 scripts/measure_timing.py --limit 16556 \
  --movie experiments/E066-pipe-top-turn/candidates/early-lip.fm2 \
  --out local/experiments/E066/early-lip-fceux-001
python3 scripts/measure_timing.py --limit 16556 \
  --movie experiments/E066-pipe-top-turn/candidates/far-lip.fm2 \
  --out local/experiments/E066/far-lip-fceux-001
```

## Return screen and paced floor-turn refinement

FCEUX independently records the left-lip state on16,472 and far-lip state on
16,488 at the native X/Y/velocity. The 500 native continuations load
destination2/0 as early as16,503. The selected left-lip short-jump history
turns left on the lower floor at16,513, X3461.625/Y128, raw−2, camera3349.
For comparison, the baseline completes its leftward floor landing at16,531.
The earlier loaded turn needs its speed rebuilt. Holding Left+B keeps it at
X3447.3125/raw−20 on16,533 versus R000 X3441.625/raw−26. None of the
tested jumps enters the correct water pipe in this screen.
[Observation evidence](evidence-turn.json)

The observed Left+B brake begins16,495. Starting it on16,493 or16,494
targets a shorter overshoot after the high pipe departure. From the selected
`early-floor-turn.fm2` at16,480, test zero through four B-only coasting
inputs from16,481 before resuming Right+B. Then start the Left+B brake
on16,493/94/95. The coasting schedule varies the force remainder available
to cross X3457 without treating equal capped X as state equivalence.
Try leftward return jumps beginning16,531/33/35/37/39/41, immediately
preceded by one Right preparation. Hold A for6/10/13 updates. Begin Down
alone on16,546 or16,553 and hold through16,565. Drop cases without a
separate Left+B update between the chosen A hold and Down request.
Exactly390 changed histories remain. They run through16,762, with the
automatic baseline and restoration control bringing the maximum to127,024
updates. This is the defined final refinement for these support histories.

```sh
python3 experiments/E066-pipe-top-turn/repair.py
python3 experiments/E066-pipe-top-turn/repair.py --check
python3 scripts/try_inputs_v3.py --config local/experiments/E066/generated/return-refinement.json \
  --movie experiments/E066-pipe-top-turn/candidates/early-floor-turn.fm2 \
  --out local/experiments/E066/refinement-001
```

## Rebuilt water entry

The final native refinement found 116 correct water arrivals. The earliest
grounded snap with the water destination active is16,511 at X3457.1875,
raw speed−2. The fastest complete local continuation jumps from the lower
floor on16,531, enters the correct pipe on16,556 and reaches playable
water on16,726. This is **7 frames late** relative to R000. The late
return reproduces across three different coasting preparations. The timing
loss is downstream of the comparatively early grounded turn.

The exact `late-water-repair.fm2` witness is frozen for one additional
original-start FCEUX observation to16,800. The purpose is to independently
check the major contacts and water arrival. See [native evidence](evidence-refinement.json).

```sh
python3 scripts/measure_timing.py --limit 16800 \
  --movie experiments/E066-pipe-top-turn/candidates/late-water-repair.fm2 \
  --out local/experiments/E066/refinement-fceux-001
```

Original-start FCEUX independently confirms the branch's loaded turn, pipe
entry16,556 and playable water16,726. Across all three native stages, 1,176
changed schedules were tested. The grounded turn moved20 frames earlier in
the selected rebuilt route. Its leftward acceleration and final jump still
cost seven frames by playable water. This closes the measured support and
return schedules. A faster route would need an earlier/cached-speed turn,
a cheaper return jump or another position or height change. Baseline finish
remains17,868. [FCEUX checkpoints](verification.json)
