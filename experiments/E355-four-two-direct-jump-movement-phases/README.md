# E355 · Check direct 4-2 roof jumps across all measured movement phases

E122 reaches the correct World 8 pipe on 7711 and playable 8-1 on
7933. A comparable latch by 7710 can reach playable 8-1 on 7912.
Use the actual playable split and the calibrated displayed axe timing
from the original start to establish a gain.

E350 found no direct fresh jump from the pinned E122 lock that could
return in time. E354 includes all measured E132 force phases for the
case where the player first relands on the roof. For a direct jump,
one of the other measured horizontal force phases could instead reach
a better turn on the first descent through roof height.

## Bounded comparison

1. Check the retained E350 receipt and reproduce its validation against
   the pinned E122 movie and the two E315 jump controls. Use E345's
   verified reader for all 64 E132 phase traces on frame 7596. They
   share X882.0625/Y32, raw and cached eastward speed 40, camera X770
   and warp control 6. Confirm the lock control is part of that set.
2. Reuse the E350 relaxed geometry and time gates, including the three
   dry running, walking and standing jump classes. `PlayerPhysicsSub`
   resets the vertical fractions at launch and `JumpSwimSub` retains the
   fall force after A is released. The first downward gate must reach
   X957 or farther east at Y32–36 for the feet to miss a normal roof
   reland. Use E342's independently bounded east wall and E145's
   feet-before-sides collision order. The relaxed screen starts from
   the same measured X and raw speed, so changing the force byte
   preserves its upper bounds.
3. Pool the exact starting movement phases in the E350 horizontal
   comparison. Before the first downward gate, retain the farthest X
   for each complete motion state and grant every lesser X within the
   screen. Use all distinct grounded input classes and Left, Right,
   simultaneous Left+Right or neither on each air update. Keep exact
   movement and collision state through first pipe height and grant the
   same favorable retreat to X812.9375 on 7710 as E350. Stop at 45
   million movement checks, 220,000 states per layer, or 120 seconds
   of model time. Report unfinished dates or layers if a limit is hit.
4. If a projected support or bypass passes, match its exact first
   downward state to a real ground and jump input history from an
   archived movie. Allow 20 million additional movement checks,
   220,000 states per layer and 120 seconds for exact position matching.
   Try up to 12 distinct native return schedules and Down timings
   through 7710. Preserve simultaneous inputs, controller 2 and FM2
   commands. Pin any earlier World 8 latch in FCEUX from the original
   start and confirm the destination and playable 8-1 split. Then replay
   the complete run from the original start in pinned FCEUX and compare
   the calibrated displayed axe endpoint. Keep full search trees and
   traces under ignored `local/experiments/E355/`.

## Result

The E132 archive contains all 64 force-byte residues divisible by
four at the same lock state, including the pinned E122 motion.
The E350 model again matches 70 updates of the unchanged movie and
70 updates of each pinned E315 jump control. The controls sample a
direct fall at X957/Y32 on 7626 and a roof reland at X954.375/Y32 on
7625.

The pooled comparison completes all 100 launch and fall cohorts in
28,640,318 movement checks, with a largest layer of 78,208 states.
Across 73 populated cohorts it admits 151,472 horizontal states at
the first downward roof-height sample, including X positions granted
by the farthest-position bound. None produces a first pipe support
or bypass compatible with the most favorable return to the mouth
on 7710. No new movie qualified for a timing replay. The comparison
covers a single direct jump from the recorded lock position.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
mkdir -p local/experiments/E355
python3 -B experiments/E355-four-two-direct-jump-movement-phases/phases.py screen \
  > local/experiments/E355/screen.json
python3 -B experiments/E355-four-two-direct-jump-movement-phases/phases.py report \
  | diff -u experiments/E355-four-two-direct-jump-movement-phases/evidence.json -
```
