# E539 · Carry the faster first jump into the direct 4-2 return

Use R000 for the displayed axe and E518's pinned 7659
right-pipe support at X937.75/Y128, raw −24. E518 reaches
raw −40 on 7669, passes over the middle pipe with two
jumps and enters World 8 on 7711. E532's one-jump route
holds Left+B after takeoff, first caps on 7671, and enters
on 7712. It is 14/16 pixel short of the 7711 mouth under
an immediate grounded Down.

The grounded facing preparation and the fresh-A update
share different friction branches. Allow the launch
without B and independent air steering through the
cap-recovery date. Compare early ascent and first head
contact, then the actual left-pipe entry. E486 already
bounds a 7710 entry from this footing under ordinary
horizontal movement. The primary local target is to
match the 7711 entry without an intermediate support.

## Bounds

- Authenticate the original-start E518 and E532 movies
  and their ordered movement against the E025 loaded
  terrain. Check `PlayerCtrlRoutine`, `X_Physics`,
  `JumpSwimSub` and `HandlePipeEntry`, including the
  grounded Down filter and the two different pipe feet.
- From the pinned 7659 support, vary the existing
  effective grounded controls and launch on 7660–7672.
  Do not admit Down before the left-pipe attempt. For
  each launch compare a continuous A hold of 1–32
  updates with all four airborne direction classes
  independently through 7671. Hold Left+B thereafter.
  Keep both lateral directions available and exclude
  intermediate middle-pipe or floor support. Use the
  favorable two-raw-unit increase per update capped
  at 40 to keep only states in reach of the 7712 mouth.
  Compare a dedicated Down through 7712, also allowing
  Down+Left on an airborne approach. Record capped
  ascent and the westmost 7710 checkpoint among the
  viable direct paths. Allow six million ordered moves
  and 150,000 distinct states per layer. Record any
  incomplete date.
- Replay up to four earlier or farther-west direct
  routes with a restored control, within 12,000 native
  advances. Pin one useful original-start winner in
  FCEUX through playable 8-1. For a genuine 7710 latch
  require playable 8-1 on 7912 and calibrated displayed
  axe timing. Preserve both controller ports, opposing
  directions and commands. Keep bulk output under
  ignored `local/experiments/E539/`.

## Results

The ordered comparison completes **1,564,359** moves.
It retains at most 40,992 distinct direct states on one
date and discards 16,388 intermediate-support transitions.
It finds 478 eligible left-pipe entries on 7712. No
direct path in this comparison admits Down on 7710 or
7711. The best retained entry is X811.25 and the best
7710 checkpoint is **X816.25**, both tying E532's
pinned direct movie.

The leading schedule releases B during the first seven
updates of the E532 jump. It has the same facing
preparation and A duration. The independent air
masks offer no position gain among the direct routes
that reach the mouth in time. No new movie qualifies for
the bounded replay. The fastest verified local entry
remains E518's two-jump return on 7711.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E539-four-two-direct-return-air-steering
python3 -B "$experiment/steering.py" | diff -u "$experiment/evidence.json" -
```
