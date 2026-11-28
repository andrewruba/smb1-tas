# E165 · Rebound from the lower raised-pipe foothold in 8-4

R000 latches the raised pipe on 16184, starts playable fish-room
control on 16354, and finishes at 17,868 displayed frames. The
earlier gate is a real latch by 16183 and correct fish-room
control before 16354. A complete gain requires original-start
playback through the displayed axe and ending in pinned FCEUX.

## Starting observations

[E129](../E129-eight-four-raised-side-clearance/README.md)
verifies the X2435.9375/Y64 Down attempt, 1/16 pixel below the
mouth threshold. Its ordinary running-approach bound also places
Mario 3/16 pixel short of an earlier 16162 right-foot contact
from the fixed room entrance. [E155](../E155-eight-four-wall-contact-model/README.md)
screens running launches from the usual 16163 Y96 support.

[E081](../E081-eight-four-elevated-foothold/README.md) has two
other original-start approaches. Both ground at **Y112 on 16163**
and preserve a running cache of 40 with raw speed zero and fresh
A available. The forward support is X2420.0625 with force 152
and facing right. The reverse support is X2420 with force 136
and facing left. There are 156 observations of each same motion
profile in the two native batches. `scout.py` pins the exact
controller movie and archived RAM for one representative per
profile. The traces and unselected movies remain local.

[E085](../E085-eight-four-walkathon-pipes/README.md) verified a
Y112 rebound in the walking category. Two airborne Left+A
updates after the first jump moved the player west and avoided
a later right-side stop. The donor room is slower than R000.
Test this steering on the measured running profiles and compare
against nearby recoveries. The donor's outcome does not establish
that a running Y112 foothold can meet R000's deadline.

In the verified game source, `CheckForJumping` chooses the jump
profile using cached speed before applying horizontal friction.
`ImpedePlayerMove` clears actual speed while preserving that cache
and the force remainder. Small Mario's right side probes add 13
to X and 24 to Y. At X2419 or greater, Y72–119 can intersect the
left pipe column's tile rows 96–143. Moving west before this check
can avoid a reset of rightward speed. Once Mario rises to Y71,
the side probe is above the pipe. The foot predicate subsequently
needs integer X2436–2444 with a Y64–68 descending contact and
effective Down. These are geometry and source conditions for this
route. The chosen input histories must still demonstrate each event.

## Fixed controller test

Replay the two archived movies from power-on in the stock PRG0
ROM. Keep their exact inputs through 16163. On 16164 choose
fresh A with neutral, Right, Left or Left+Right. On the next
updates test no preparation, two Left updates, Left then two
neutral updates, neutral/Left/neutral, two Left and two neutral,
four neutral, Left+Right/Left/neutral, or Right and two neutral.
Follow each preparation with continuous Right+B through 16182.
Hold A for 5–14 updates from takeoff, independently of steering.
Use Down or Right+B+Down on 16183 and Down alone on 16184–16185.
A combined directional pulse can request entry only when the
update begins airborne. Preserve both-controller port configuration,
controller 2, original commands, and the later input rows.

Test 640 configured histories per seed before deduplication, with
one baseline and one restoration control each. The combined ceiling
is 362,314 native advances through 16420. Record first accepted jump,
side corrections, first Y64 support, effective Down, actual engine-3
pipe latch and playable fish room at castle pointer 101, entrance 12,
and player page 12. Use the native trace to rank real states. An earlier
latch or materially stronger footing earns pinned FCEUX verification.
An earlier room earns a separate continuation to the calibrated finish.

```sh
python3 experiments/E165-eight-four-raised-pipe-approach/scout.py forward --check
python3 experiments/E165-eight-four-raised-pipe-approach/scout.py reverse --check
python3 experiments/E165-eight-four-raised-pipe-approach/scout.py forward
python3 experiments/E165-eight-four-raised-pipe-approach/scout.py reverse
```

The bounded harness runs only controller playback and read-only
observations. Generated configs, exhaustive traces, and unselected
movies stay under ignored `local/experiments/E165/`.
