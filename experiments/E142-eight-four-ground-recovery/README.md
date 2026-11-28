# E142 · Build leftward speed after the grounded 8-4 turn

R000 enters the water pipe on 16549 and starts playable water
on 16719. An actual 16548 latch could save one displayed frame
from the 17,868-frame baseline.

E039 records loaded grounded starts as early as 16507. Its
16512 start at X3456.9375/raw −2 has more time on the floor
than the ordinary airborne turn. Previous recross returns
mainly held Left+B on the ground. `GetPlayerAnimSpeed` can
reset a slow skid. `X_Physics` selects friction using the old
facing and moving direction. Alternating controller masks
may build leftward speed faster from an already loaded floor.

Reconstruct up to twelve archived E039 states per frame on
16507–16519 with ground Y128, destination 2/0, all collision
bits open and zero side timer. Rank by the relaxed deadline
position, retaining distinct X, speed, force, cache, facing
and moving direction. Include all observed loaded E106
grounded recross trials. Re-run these exact prefixes in the
native harness to read the running flag and running timer.
There are at most 180 prefixes plus two controls.

From those observations try every combination of Left, Right,
B and Down on every ground update through 16532. Keep the
furthest-west position at the same frame and exact horizontal
physics tuple within the modeled X3422–3506 flat floor. Report
any earlier west boundary crossing separately. Use E139's
relaxed return and eight-pixel margin, at most 30 million
transitions and one million retained states per update.

Replay up to 16 distinct leaders. A real pose passing the
relaxed deadline earns an actual jump and Down continuation.
Verify any earlier transition and full displayed finish from
power-on in pinned FCEUX.

```sh
for stage in anchors screen replay; do
  python3 experiments/E142-eight-four-ground-recovery/ground.py "$stage"
done
```

Bulk observations and unselected movies stay in ignored
`local/experiments/E142/`.

The initial anchor run decoded the older E039 movie masks
using the horizontal physics model's bit order. It restored
only the E106 branches and stopped before running the model.
The corrected anchor batch uses the E039 archive's original
high-bit-first movie order.
