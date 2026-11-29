# E315 · Steer short 4-2 roof hops before the falling corner

E122 enters the World 8 pipe on 7711 and starts playable 8-1 on 7933.
A correct latch on 7710 can test the earlier playable interval at 7912.
The next playable split and original-start displayed axe determine any
run-time gain.

## Exact starting state and archive

Use the pinned [E122 movie](../E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2)
through 7596, when Small Mario is grounded at X882.0625/Y32, with raw
and cached speed 40, force 72, rightward facing and motion, camera
X770 and warp control 6. The right roof edge clears the left foot at
integer X957. At running cap, the first possible reach is 7626. A
short fresh jump can bring Mario back toward the roof with downward
speed while he is approaching that edge.

Reuse the exact 2,210 input histories in the completed local E122
`agent-roof-early-hop/defined.json` archive. They cover launches
7597–7606, holds 1–10 where archived, neutral or Right glides, and a
single sustained Left switch on 7618–7630. Keep their original A and B
bits outside a changed corner window. The closest saved short-hop
right-pipe support is X946.875/Y128 at raw −18 on 7659. It projects
X826.25 on 7710, 13.3125 pixels short of the mouth. The new comparison
can steer before the first falling corner instead of committing to
the archived reversal. E313 starts with holds of eleven updates.
E253 follows new run-offs after Mario has already landed on the roof.

## Bounded corner inputs

Validate the E313 movement calculation against every unchanged pinned
update from 7596 through 7666 and the E122 archive's measured first
clearance and pipe-support states. Extend the archive's fixed Left+B
suffix to 7666. Calculate the first descending Y32 and Y44 updates
for each saved launch and A hold, using the same vertical arithmetic
as E313.

For either threshold, fork one update before its calculated crossing
if the first edited update is 7624–7631 and the immediately preceding
pose is airborne at X944–976, falling at Y60 or higher on screen.
Require that the original hop has not landed again before the fork.
On each of the three updates beginning there independently choose
neutral, Left, Right or Left+Right. Hold B and preserve any scheduled
A on those three updates. Resume the saved schedule thereafter.
Keep one real controller prefix per identical movement state, frame
and remaining pad sequence. Preserve both controller ports and all
movie commands. This gives at most 282,880 changed window histories
and 13 million modeled advances including the fixed schedules.

Observe roof reland, first changed side or foot response, earliest
falling crossing of the lip on 7626–7631, clear westward movement at
Y56–63, and first right or middle pipe support or east-side bypass.
For supports and bypasses, use E131's generous westward acceleration
bound through 7710, with raw magnitude capped at 40 and a maximum
World 8 mouth position of X812.9375. Record the best bound separately
from the earliest local contact.

Replay at most sixteen distinct leaders in the native harness through
7666, with original and restored controls and at most 9,000 native
advances. Check movement and warp lock against the model. Pin up to
two qualifying or meaningfully distinct contact results from power-on
in FCEUX. An actual state with enough return pace warrants a separately
defined route to the Down latch and playable split. Keep exhaustive
observations under ignored `local/experiments/E315/`.
