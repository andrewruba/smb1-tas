# E126 · Change direction on the last 4-2 clip landing

R000 is the parent record at 17,868 displayed frames. E122
enters the correct source pipe on 7161 and the World 8 pipe
on 7711. An earlier source entry could move the World 8
pipe onto the 7710 gate. Score actual playable 8-1 and the
calibrated displayed axe from power-on.

## Hypothesis and inputs

E122's [wider approach](../E122-four-two-facing-clip-exit/candidates/wider-approach.fm2)
is at X476.5625/Y122 on 6793 while being pushed right,
with camera 361. By 6796 it is grounded at X479.5625/Y128,
raw speed zero, moving and facing left. Its 6797 Left+Right
and 6798 neutral-direction jump use two more inward pushes.
It reaches X495.5/Y112 at raw 24 on 6814 and retains 133
integer camera pixels. The middle route reaches X1335.4375
on 7152, 1.1875 pixels short of E122's ordinary 7160 bound.

`ImpedePlayerMove` corrects the position and refreshes the
side timer only for an eligible speed sign. `ChkMoveDir`
can change moving direction while preserving facing during
air movement. A tiny positive speed on the landing update
could leave facing left and moving right, allowing doubled
air acceleration on the next update. The tradeoff is losing
an inward pixel and perhaps unfreezing the camera earlier.
Observe both quantities on the actual inputs.

Begin after 6793 from the exact E122 leading, phase-3 or
wider movie. Independently choose B-only, Left+B, Right+B
or Left+Right+B on 6794–6796. Compare these departures:

- Fresh A on 6797 with B alone, or with Right+B.
- Fresh A on 6797 with B alone and a B-only coast on 6798.
- Left+Right+B on 6797 and A+B on 6798, followed by Right+B,
  one B-only coast, or a second A update with Right+B.

End on 6819, with continuous Right+B filling the later rows.
Keep controller 2 and all movie commands. Each of three
batches has 384 configured histories plus the two parent
controls. The ceiling is 50,487 native frame advances. Record
the first deep floor, last held-camera update, and the first
running support. A competitive earlier support with sufficient
camera separation earns a defined continuation through source
pipe entry. Keep exhaustive output under `local/experiments/E126/`.

```sh
for seed in leading phase3 wider; do
  python3 experiments/E126-four-two-landing-direction/nudge.py "$seed" --check
  python3 experiments/E126-four-two-landing-direction/nudge.py "$seed"
done
```

## Transfer the earlier running support

The three native scouts reached upper floor on 6813, one
frame earlier than the wider parent. The earliest leads with
enough camera separation are the [phase-3 departure](candidates/phase3-early-floor.fm2)
at X493.125, force 120, and the [wider departure](candidates/wider-early-floor.fm2)
at X493, force 24. Both have raw 24 and camera 361. The
farther X494.625 early support has only 129 separation.

From each selected movie through 6813, run Right+B with one
Left+B preparation on 6814–6818. Start Right+B+A on the next
update and hold A for one to six updates. Transfer E117's
middle route beginning with its 6837 input, shifted by three,
two or one updates earlier, unshifted, or one update later.
Keep the same commands and controller 2. This is 150 changed
histories per seed with two parent controls, bounded to 58,341
frame advances each. End on 7152 and compare actual X and
camera with the wider E122 approach and the earlier latch
bound. Pin the best useful approach from the original start.

```sh
for seed in phase3 wider; do
  python3 experiments/E126-four-two-landing-direction/transfer.py "$seed"
done
```

### Ordinary acceleration from the phase-3 support

The strongest phase-3 transfer reaches X1335.4375 through
7152, matching E122's X with 132 pixels of separation. Its
strongest settled recovery on 6843 is X562.9375. Check the
[whole transfer movie](candidates/early-floor-transfer.fm2)
from power-on in pinned FCEUX. Validate the seven ordinary
horizontal state fields and exact X on every update from
6813 through 6843 against E108's movement step.

Then independently allow ground or air dispatch with every
ordinary movement class after the measured 6813 support.
Keep only the most advanced X for each identical movement
state and frame. A cap state can continue at raw 40. To prune
other states, grant +2 raw speed per update up to the cap.
Limit the calculation to 350,000 states per frame and 35
million transitions. The optimistic position needed on 6843
is X564.125, before any later motion loss. This bound leaves
new geometric displacement outside its scope.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E126-four-two-landing-direction/candidates/early-floor-transfer.fm2 \
  --out local/experiments/E126/fceux-transfer-001 --start 6793 --end 7152
python3 experiments/E126-four-two-landing-direction/bound.py \
  > local/experiments/E126/acceleration-bound.json
```

## Verified result

All 1,152 changed scout histories and 300 changed transfers
completed, with one restoration comparison per batch. The
farthest 6813 support uses Right on the landing and leaves
129 integer pixels of separation.
The neutral departure from the phase-3 start stays at 132
pixels and obtains the running support one update earlier.

Pinned FCEUX confirms the selected phase-3 transfer at
X493.125/Y112 on 6813, X562.9375 on 6843 and X1335.4375
on 7152. Its camera separation at the source approach is 132
pixels. The earlier wider-seed departure reaches X1334.9375
in the native transfer. Neither transfer reaches the ordinary
7160 source-pipe gate.

The movement model agrees with all 30 observed updates from
the phase-3 support. After 375 distinct movement transitions,
every retained candidate matches or trails the observed
X562.9375 projection on 6843. That is 1.1875 pixels short
of X564.125. This closes the ordinary acceleration follow-up
from that exact support. A different contact could still
change the position or camera before the source pipe.

[`catalog.py`](catalog.py) verifies the [compact evidence](evidence.json)
against the input definitions, five native batches and pinned
original-start transfer replay.
