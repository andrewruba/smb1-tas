# E131 · Interleave braking before the 4-2 warp-roof edge

R000 is the record at 17,868 displayed frames. The pinned
[E122 movie](../E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2)
enters the World 8 pipe on 7711 and starts playable 8-1 on 7933.
A live pipe entry by 7710 earns an original-start 8-1 split
check. Calibrated displayed axe timing and the ending establish
whether a full movie saves time.

## Starting state and hypothesis

E123 reaches the first raised floor two updates earlier. The
[E123 movie](../E123-warp-room-ground-start/candidates/earlier-high-floor.fm2)
is already at the same X and raw running speed as E122 at that
first support. Both reach the roof warp activation on 7596 at
X882.0625/Y32, raw 40, stored force 72 and camera 770. Earlier
vertical footing has no horizontal lead to carry to the edge.

E122 brakes on 7623, first leaves the roof at X957 on 7631 and
clears the side probe at X958.4375/Y56 with raw speed −5 on
7641. It lands on the right pipe on 7659 at X937.75 with raw
speed −24. The pinned 7710 pose is X815.1875/Y125, 2.25
pixels east of the last X for the two pipe-mouth foot samples.

The verified game uses the old facing in `X_Physics` and can
change it before `ImposeFriction` on a grounded update. The
simultaneous Left+Right input can cap Mario to raw 24 while
creating a doubled coast or brake. A second or third grounded
direction change can shift the point where Mario reaches the
edge with enough velocity to fall, and could improve his
leftward motion as the side sample passes below the roof.

## Finite clean-run-off screen

Start with the pinned E122 warp activation on 7596. Through
7620 keep raw 40 and grounded Y32 with Right+B or B alone,
retaining one history per distinct grounded physics state.
From 7621 through 7632 use every combination of Left, Right,
and B on each grounded update. Merge only exact X and
horizontal physics states. Discard still-grounded states if
immediate raw 40 could no longer reach X957 by 7632. Keep
only the first run-off for each same-frame pose and screen
at most one million grounded states in any frame and 40
million grounded transitions in total.

For each run-off within X957–963, compare continuous Left
and one to three initial neutral or Right updates before
sustained Left. Reject a trajectory if a metatile needs
a side correction or if it returns to roof support. Use the
loaded roof and right-pipe geometry and the ordinary dry-fall
arithmetic. Stop at the first Y128 right-pipe support or on
7660. Check the model against every pinned parent update
from 7597 to the right-pipe landing before using it. The
no-contact screen leaves jumps and deliberate inward
contacts outside its scope.

Rank measured support by the optimistic target position on
7710 with up to two more raw leftward speed units per update
and maximum raw magnitude 40. Replay at most 48 distinct
leaders natively to check their geometry, plus parent and
restoration comparisons. A new support within the necessary
X812.9375 mouth bound earns a separately bounded return and
actual Down-latch test. Keep the original commands and
controller 2. Only controller 1 inputs change. Keep full
runs and unselected logs under ignored `local/experiments/E131/`.
