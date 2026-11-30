# E348 · Check the 4-2 roof return with a slower retained fall force

E122 and E311 latch the World 8 pipe on 7711. An equivalent
latch by 7710 can catch the earlier playable 8-1 start on 7912.
Require the actual destination and playable split, then the
calibrated original-start axe for a complete run claim.

E342, E343 and E345 use the dry running fall force 144 for their
grounded no-jump run-offs. In the verified `PlayerPhysicsSub`,
the cached-speed jump class writes
`VerticalForceDown` to 96 or 112 for a walking or standing
jump. `LandPlyr` clears vertical speed and movement force.
`FallingSub` then uses the retained falling force when
Mario leaves an edge without a jump. At lower gravity Mario
has more airtime to turn, which may change the position and
speed at the first right-pipe support. The extra time also
costs supported return updates. E118's fresh-hop witness
confirms a force-96 corner correction and supplies a control.

## Bounds

Use E342's pinned E122 trace and E025 loaded warp-room geometry.
Verify E118's force-96 foot checks and the known force-144 dry
collision profiles. For each force 96 and 112, start grounded
at Y32 and Y speed and velocity fraction zero. Compare all
256 vertical position-fraction bytes, grouping only profiles
with the same per-update tile rows, landing decisions and
first pipe-height sample.

Use E342's relaxed dry horizontal rules, including both moving
directions at zero raw speed, the actual feet-before-sides probe
order and the independent east-wall bound. Grant every positive
first-departure X/speed pair allowed by the roof edge and running
cap. Start at the earliest physical departure 7626, but also
compare the admissible ground pairs from the running-position
ceiling at 7620 for each later date through 7635. Relands after
departure end a branch. At pipe height grant the relaxed
westward acceleration and any one-pixel correction used by E342.
Report the best support and the best bypass separately. A later
departure for the same pose and fall profile cannot gain time.
Use up to 28 million movement checks and 60,000 states per layer.
Report incomplete classes explicitly.

If the relaxed comparison permits a qualifying position on 7710,
test up to 512 controller histories with a slower earlier roof hop
and reland from E310, then an ordinary run-off in the matching
date band. Check the actual retained fall force and X position,
using no more than 150,000 native advances. Independently pin useful
changed moves in FCEUX. Any new earlier World 8 entry requires a
full timing replay. Preserve both controller ports and all commands
except the named controller 1 masks. Keep bulk output in ignored
`local/experiments/E348/`.

## Charge the slow jump needed to reach the roof

The initial envelope finds relaxed World 8 returns with granted
earlier release states. It reaches the movement limit with two
fraction profiles outstanding. Give those two profiles a separate
eight-million-check allowance and keep the same geometry and
score.

Before any controller scout, compare the position and speed that
can actually fit a retained slow jump after warp-room opening.
The room starts below Y32 and its static terrain cannot move Mario
up to the roof without a later jump. The final jump before the
Y32 support must use the slow class if it retains force 96 or 112.
Its first update uses upward force 30 or 32. Even switching to
fall acceleration on the very next update, −4 raw vertical speed
requires at least 12 or 10 updates, respectively, before an
ordinary landing. Those updates allow at most raw X speed 24.

From the verified 7268 running-position ceiling, grant full cap
before that final airborne interval. Grant every horizontal speed
from −24 to +24 before its last 12 or 10 updates. Keep the largest
position at each landing speed using at most two raw units of
horizontal change per update. For the subsequent roof ground steps,
use E342's generous speed transitions, including the grounded cap
and skid. Admit every earlier position with the same speed and
allow an extra one-pixel east correction whenever raw speed is
nonpositive. The resulting maximum prior position at each speed
bounds every proposed dry first departure. Only a relaxed fall root
that also passes this position-and-speed check earns the previously
defined controller scout.
