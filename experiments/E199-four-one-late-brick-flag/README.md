# E199 · Use the late coin brick to approach the 4-1 flag

R000 starts playable 4-1 on 3981 and 4-2 on 6584, then
finishes on 17,868 displayed frames. Its low flag grab on
5424 is at Y164. Castle task 2 starts on 5550 and the
six-interval timer is written on 5923. On this loading path,
a write by 5914 predicts playable 4-2 on 6563. Score the
actual next playable split and check the displayed axe and
ending from power-on in pinned FCEUX for any improvement.
[E043 replay](../E043-screen-edge-ending/low-contact-source.md) ·
[E054 timing](../E054-route-prerequisite-audit/ending-clock/README.md)

## Use the brick beyond the staircase

On 5350 R000 is at X3420.5/Y64 on the last staircase, with
raw and cached horizontal speed 40. Its next long jump
passes the late brick while Mario is around Y54. The parsed
terrain contains a multi-coin brick (`$58`) at X3520/Y144.
Skipping or shortening that final stair jump could let Mario
land on the brick at Y112. A fresh jump or a run-off from
that support changes the descending height near the flag.
The brick and baseline poses come from the pinned E025 and
E043 observations. The object is identified by `prg.asm`
`BrickWithCoins` and `PlayerHeadCollision`.

At the pole, `DoFootCheck` tests the left and right feet
before the side probe. `LandPlyr` snaps Y down to a block
boundary and clears the vertical speed and force. A side
correction can clear raw horizontal speed without clearing
its cached value. A fresh A on the next grounded update
uses that cache in `CheckForJumping`. From Y176 the running
jump can reach Y166 on the second update, where the usual
walking jump instead samples Y168. The pole still needs
integer X3590–3593 at the side sample. If the direct grab
occurs at Y165–167 with rightward moving direction, the
next automatic foot check can take the impedance path and
set the castle-task collision bit early. E043 bounds the
distinct high-grab screen-edge route and has no measured
controller attempt at this low contact.

## Fixed native comparison

Branch after 5350 of the pinned original-start R000 movie.
Use Right+B through 5420. Compare no A, and a fresh A on
5351–5366 held for one through eight, ten or twelve updates.
For each policy also try one Left-only update on 5351
where it does not replace its A edge. Preserve controller 2,
the original movie commands, and all other rows. Run the
312 distinct changed histories through 5440 with one direct
and one restored R000 control, for at most 33,610 native
advances.

Observe actual Y112 brick support, clock, near-base Y176
ground, the cached speed on that update, and the first
direct flag grab. Keep events and raw snapshots under
ignored `local/experiments/E199/`. If brick support is
reachable, take at most eight distinct support states into
a separately defined run-off and jump comparison. Select
by support frame, X, raw and cached speed, direction and
position fraction. An ordinary low grab earlier than 5424,
a Y165–167 contact, or a different ending state earns
original-start FCEUX section timing and, if the split is
earlier, a calibrated full-run replay.

```sh
python3 experiments/E199-four-one-late-brick-flag/scout.py --check
python3 experiments/E199-four-one-late-brick-flag/scout.py
```
