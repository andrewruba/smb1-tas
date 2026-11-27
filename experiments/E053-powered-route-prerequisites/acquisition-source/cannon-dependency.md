# The downstream Bill wait cannot repay this upstream pickup

Source/evidence correction to the original affordability question. No new inputs
or emulator runs. The already observed pickup and the conditional fresh jump
remain useful states; neither makes the final Bullet Bill wait independent of
arrival time at its cannon.

## Measured dependency

The lower cannon is X3056/Y192. Its Bill initializes atX3056/Y184 on12224 and
first flies right on12225. R000 first reaches the accepted rightward-position
band on12223, X3098.9375; the preceding frame isX3096.4375. Stomp occurs12471,
then flag12475. The major Mario slowdown starts12275, **after** Bill flight.
Thus its113.05 capped-frame-equivalent slowdown is time spent letting an already
launched projectile travel. An earlier pickup that delays arrival at this
cannon normally delays the projectile as well.

`BulletBillHandler` chooses direction from integer Mario position, not facing.
The carry-sensitive acceptance test requires Mario integerX>=3097 for this
rightward shot; its speed is raw24=1.5px/update (`prg.asm:5727–5762`). E013 and
E016 independently document and replay this prerequisite. Free slot/cooldown
and favorable RNG are additional gates, not alternatives to the X threshold.

## Optimistic lower bound for this powered parent

Start from the actual powered cleanup11710, X1609.875. Grant immediate raw40,
no further acceleration loss, no terrain cost and perfect cannon allocation.
It still takes `ceil((3097−1609.875)/2.5)=595` updates to reach the acceptance
band: earliest12305, already80 frames after R000's flight. This grant is faster
than both the actual recovery and the proposed post-growth hop.

For a deliberately generous **single ordinary lower-Bill bounce** bound, grant
the minimum land jump gravity30, zero initial vertical fraction, uninterrupted
maximum horizontal speed and any ideal contact height. A Bill stomp writes
vy−3 (`10621–10669`). Gravity needs at most`ceil(768/30)=26` updates to make that
speed nonnegative (`4858–4867`, `6664–6699`). An ordinary rising low flag contact
can therefore be no more than65px horizontally after that bounce. Using the
earliest flag alignmentX3446, Mario must bounce atX>=3381. Big Mario's left
edge isX+2 and the Bill's right edgeX+13, requiring Bill integerX>=3370.

Even granting initial Bill fraction255/256, travel from3056 to3370 needs
`ceil((3370−3056−255/256)/1.5)=209` active updates. Granting accepted movement
on12305 itself puts the earliest stomp at12513. Granting an immediate flag on
that same update is more generous still. The ordinary Bill mechanism therefore
cannot reach the roughly12470 powered-parent contact gate; the missing margin
exceeds40 frames even before its actual post-bounce travel and all route costs.

For comparison with the clock, this parent's measured growth freezes59 normal
timer updates. The unchanged gameplay-clock schedule then gives339 at an
optimistic12513 contact. Even granting Star2 on the contact frame and no
fireworks, the ordinary countdown/flag delay requires task4 no earlier than
12513+339+33=12885, later than the shifted12846 boundary identified by the root
timing audit. Later ordinary contact cannot improve C+clock because the clock
falls only once per24 active updates. This arithmetic is conditional on no
additional timer-changing mechanism; it is not a new complete ending replay.

Scope matters: this closes repayment through one ordinary lower-Bill bounce
from the measured powered pickup state. It does not close a separate full-flag
shortcut, another bounce/position writer, altered cannon object coordinates,
or a genuinely different powered route. A wider enemy box alone does not
remove the flight-distance dependency; it was already granted in the bound.

## Collecting the same mushroom after the shot is not an ordinary substitute

The unchanged mushroom is erased11699, long before cannon activation. It moves
right at only1px/update after11687 (`6110–6130`, observed E025 rows). Even grant
it immediate motion from the original11620 spawn. By12470 it could reach at
mostX2450. A player atX3097 has a forward camera at least2842 under the generous
255px screen-separation limit; powerup46 must remain at or right of camera−72,
at least2770 (`OffscreenBoundsCheck`, `10168–10215`). Keeping that ordinary item
alive until cannon acceptance would require at least1170 one-pixel movements,
already beyond the relevant timing window. The actual delayed emergence is
slower. There is no ordinary camera rollback to return to the original block.

This is not an item-transport glitch analysis. It explains why merely postponing
collection until the existing Bill is in flight does not make the same pickup
free. The original pickup pilot should be cataloged as acquisition/state
discovery; an actual gain now needs a different powered payoff, not a claim that
the113-frame wait was available before the shot.

## Inputs read

The source and E025 hashes are already pinned in `source-facts.json`.
Additional exact files are pinned in `cannon-dependency-pins.json`:
E013 README, E016 TARGETS and E050 timeline. No historical evidence was changed.
