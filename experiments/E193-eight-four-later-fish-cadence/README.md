# E193 · Check the short later-fish timer in 8-4

R000 latches the water pipe on 16549, starts playable water on 16719 and
finishes on displayed frame 17868. Its third flying fish appears on
16525 at Y248 and is still at Y147 on 16548. A fish born substantially
earlier could give Mario a different return-side bounce. This check
examines the unused later spawn opportunity in an exact retained route.

## Measured prerequisite and prediction

[E105](../E105-eight-four-nearer-fish/README.md) records nine histories
where the second fish appears in slot 3 on 16473 and sets the birth
timer to 16. The furthest-right live history, `both-16427-h4-p4`, has
Mario on the lower floor at X3351.4375/Y128, raw speed 40, with camera
X3239. Slots 0–3 contain flying fish, Piranha, Piranha and flying fish.
Slots 4 and 5 are empty. The new fish is at X3287/Y248 and the older
one at X3296.125/Y113. Both move right at 2.125 pixels per update.

The next timer-zero opportunity is 16489 if the ordinary game timer
continues. Even granting cap speed and the shortest ordinary camera
separation with an extra pixel of rounding, the camera can reach at
most X3312 by then. The left plant at X3272 stays active until camera
X3328. `OffscreenBoundsCheck` adds 56 to the low byte with carry, then
subtracts 72. When the addition wraps, the page is only adjusted by
the later subtraction. This temporarily moves the comparison boundary
backward. The ordinary R000 trace confirms the plant's erasure as the
camera reaches X3328 on 16497. Rightward movement also leaves both live
fish well behind and short of automatic removal through the first
opportunity. A different collision or camera change lies outside this
prediction.

If slot 4 evaluates the next birth, `InitFlyingCheepCheep` reads its
random byte and reloads the timer before checking whether the slot can
hold a flying fish. The saved normal frame-16489 random phase gives a
96-update reload for slot 4. The predicted outcome is an observed
timer increase, with the same four active actors and no third fish.
The actual frame and activity also depend on the ordinary level parser.

## One fixed original-start confirmation

Use the exact E105 original-start movie through 16473. Hold Right+B+A
on 16474–16496 and Right+B on 16497–16527 to cross the pipe and continue
right. Preserve all movie commands, controller 2 and every other row.
One pinned FCEUX replay records full game RAM on 16473–16527, including
all six actor flags, IDs, positions and speeds, the timer, the camera,
normal control and parser state. Compare the first frame with the
archived native branch and inspect each timer reload and fish birth.
No other gameplay schedule is in scope.

An actual new fish by 16502 with return-side position and height able
to support Mario by the 16548 pipe gate would earn a separate, exact
controller continuation. Confirm a real water transition and the full
original-start displayed finish before claiming any time saved. If the
predicted birth is rejected, end this cadence comparison. It covers
the retained short-timer route only.

```sh
python3 experiments/E193-eight-four-later-fish-cadence/observe.py check
python3 experiments/E193-eight-four-later-fish-cadence/observe.py prepare
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E193/cadence.fm2 \
  --out local/experiments/E193/fceux-cadence-001 --start 16473 --end 16527
python3 experiments/E193-eight-four-later-fish-cadence/observe.py catalog
```

## Verified result

Pinned FCEUX 2.8.0 replays the [selected movie](candidates/cadence.fm2)
from power-on. All 2 KiB of game RAM at 16473 match the archived native
branch. On 16488 the timer is 1. On **16489** it reloads to **96** at
camera X3279, with both flying fish and both plants still active and
slots 4 and 5 empty. The timer reload with no fish birth matches the
slot-4 rejection predicted by the source. These are frame-end
observations of all six slots and the timer.

The left plant disappears on 16509 at camera X3329, with 76 updates
remaining on the timer. The replay stays in normal control through
16527 and records no new fish after 16473. The proposed later bounce
therefore has no actor in this tested route. No pipe or finish timing
test follows this cadence. [Compact evidence](evidence.json)

```sh
python3 experiments/E193-eight-four-later-fish-cadence/observe.py catalog \
  | diff -u experiments/E193-eight-four-later-fish-cadence/evidence.json -
```
