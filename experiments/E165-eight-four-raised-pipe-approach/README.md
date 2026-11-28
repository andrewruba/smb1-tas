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

## Verified results

All 1,280 changed histories accept the 16164 jump. Both original
movie restoration controls pass. There are 470 changed histories
with recorded Y64 support by 16183, including 136 first supports
on 16177. None of the histories latches the pipe through 16185 or
reaches playable fish-room control through 16420.

The [reverse footing](candidates/reverse-footing.fm2) gives the
strongest Down state. It accepts the jump at X2419/Y107. Airborne
Left on 16165–16166 moves it west to X2418.6875 and avoids another
right side stop. On 16172 it has recovered to X2418.9375/Y72 at
raw speed 4. It first lands on 16183 with Right+Down still effective
at X2428.375/Y64 and raw speed 22, **7.625 pixels short** of the
entrance. The [forward footing](candidates/forward-footing.fm2)
takes an extra westward correction, lands on top on 16177 and
reaches X2425.125 with effective Down on 16183.

Pinned FCEUX 2.8.0 verifies both Y112 starting states, both
jumps and the closest Down states from the original start. All
44 overlapping full game RAM observations agree with native
playback. The two Left inputs change the way Mario clears the
side, but the lower launch remains behind the 16183 mouth gate
in these tested schedules. No full-run timing is claimed.
[Compact evidence](evidence.json) includes the replay hashes and
checkpoints for both footholds.

```sh
for seed in forward reverse; do
  QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
    python3 experiments/E105-eight-four-nearer-fish/verify.py \
    --movie "experiments/E165-eight-four-raised-pipe-approach/candidates/$seed-footing.fm2" \
    --out "local/experiments/E165/fceux-$seed-001" --start 16163 --end 16185
done
python3 experiments/E165-eight-four-raised-pipe-approach/catalog.py
```

## Delayed Y96 support check

The [E102 delayed wall landing](../E102-eight-four-delayed-wall-landing/README.md#results)
first grounds on 16164 and reaches X2433.8125 on 16183 in pinned
FCEUX. To assess a different continuation without replaying more
histories, `late_bound.py` reads the exact E081, E102 and E109 Y96
supports from 16164–16169. It runs the E155 movement arithmetic from
those states, plus one ordinary grounded wait where it retains
16164 support. The model tries fresh A holds of one through six
updates, independent air directions, grounded direction and B
choices, and the same Down alternatives as E155. It matches 1,016
archived support updates in addition to E155's 80 pinned checks.

Across 337 distinct roots and 289,999 source-model transitions,
the strongest modeled Down reaches X2434.0625 on 16183, **1.9375
pixels short**. No selected launch from 16165 or later reaches even
X2433 at the deadline. No controller continuation was added for
these modeled poses. Other contact geometry or an earlier room
arrival lies outside this delayed-support calculation. The
[arithmetic evidence](late-evidence.json) is separate from the
two pinned controller replays above.

```sh
python3 experiments/E165-eight-four-raised-pipe-approach/late_bound.py
```
