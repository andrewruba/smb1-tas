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

## Verified result

The model matches all 70 unchanged E122 updates and 1,808 saved
short-hop milestone poses. Across 1,355 distinct window starts and
86,720 changed window histories, it completes 3,468,044 movement
advances. The 16 selected native replays match the arithmetic on all
1,120 updates and retain warp control 6. Both selected power-on
FCEUX replays match all 71 native full-RAM samples.

The [best support](candidates/support.fm2) changes the three masks on
7624–7626 to Left+B, Left+B, and Left+Right+B. It lands back on the
roof on 7625 at X954.375 with raw +38, then leaves its edge on 7627
at X957.25 with raw +22. It lands on the right pipe on **7655 at
X954.375/Y128 with raw −24**. The optimistic return reaches X820.375
on 7710, 5.875 pixels ahead of the fixed short-hop comparison and
**7.4375 pixels east of the World 8 mouth**.

The [falling-lip replay](candidates/falling-lip.fm2) uses Right+B on
7625 and B alone on 7626–7627. It crosses at **X957/Y32 on 7626**
with downward speed +4 and eastward raw speed +40. The east wall
stops Mario on 7636 at X978.375/Y72. He passes pipe height on the
east side. The best modeled bypass from a separate history is
X963/Y134 on 7652 with raw −24 and projects X821.5 on 7710.
No support or bypass qualifies for a World 8 latch attempt.

[Compact evidence](evidence.json) retains the two replay hashes and
their relevant contact frames.

```sh
python3 -B experiments/E315-four-two-short-hop-corner/short_hop.py check
python3 -B experiments/E315-four-two-short-hop-corner/short_hop.py screen
python3 -B experiments/E315-four-two-short-hop-corner/short_hop.py native
for case in support falling-lip; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
    experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E315-four-two-short-hop-corner/candidates/$case.fm2" \
    --out "local/experiments/E315/fceux-$case-001" --start 7596 --end 7666
done
python3 -B experiments/E315-four-two-short-hop-corner/short_hop.py report \
  | diff -u experiments/E315-four-two-short-hop-corner/evidence.json -
```
