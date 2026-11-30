# E491 · Check whether a source-side stop can replace braking on the wide routes

R000 is the full-run reference. E311 and E286 carry 132 and 133
integer camera pixels from 6843. E306's ordinary zero-scroll
braking reaches only X1347.375 and X1346.875 respectively for a
7160 latch. That calculation excludes terrain speed resets.
E485 bounds source resets on the faster 131-pixel line, where
the camera also needs an extra pixel. Here the existing camera
gap is sufficient, so a later stop could serve only as braking.

The source `DoFootCheck` can clear raw speed by correcting a
deep foot, but that branch exits before the pipe handler. A
right-side correction also clears the speed in the relevant
direction and needs the left side probe to miss. The goal is
to enter the intended 47/0 pipe by 7160, enter World 8 by
7710, and reach playable 8-1 by 7912. Score a full improvement
with pinned original-start FCEUX and the calibrated displayed axe.

## Bounds

1. Authenticate the E288 pinned remake and wide traces with the
   exact movies and E306 checksums. Count all physical horizontal
   steps on 6844–7142 and compare them with the raw-40 running cap,
   including sprite size, camera gap, side timer and transition
   states. Recheck the overlapping E311 transfer samples. Identify
   any physical distance loss or separate east movement.
2. Reuse E450's favorable post-reset recurrence from the
   6843 cap line through 7160, granting ordinary east
   acceleration and later one-pixel corrections before the
   final foot. For a first east correction grant E450's fastest
   brake, walking clamp and skid. Compare all first reset dates
   and distinguish necessary position before the foot from
   eligibility for zero-scroll Down.
3. For any pace-admitted later west reset, verify the loaded
   source pipe and adjoining tile rows in both trace files.
   Derive the greatest X of a right-side-only reset. Also screen
   a first deep descending stop after passing the shallow
   Y128–132 pipe-top band. Grant the largest dry vertical
   step and full running travel to the first solid feet. If
   earlier shallow footing followed by a fresh A could change
   this order, give every ordinary jump class and A hold and
   compare the first possible nonascending update. Include
   backing off the west edge separately. The bound covers dry
   movement and ordinary terrain collisions in the measured pipe
   corridor. Actor carry and a terrain change are separate.
4. Check at most 1,500 frame/geometry cases and 6,000 dry
   jump-profile updates. If a path still reaches the real
   mouth, replay at most four FM2s to the intended source room
   and verify earlier section timing from power-on. Preserve
   the opposing directions, controller 2 and movie commands.
   Keep any bulk results under ignored local/experiments/E491.

## Results

Both power-on approaches move exactly **40 sixteenths on
every one of the 299 updates** from 6844 through 7142.
They keep the measured camera gaps, with no side timer or
horizontal platform carry. The E311 transfer matches all
300 shared position, camera and raw movement samples.
The ordinary movement deficits of 10/16 and 18/16 at the
7160 pre-latch position have no earlier loss to recover
between the shelf and the source approach.

| Route | First west reset allowed by pace alone | Best position after an allowed source-side reset | Best first east reset |
| --- | ---: | ---: | ---: |
| Remake at gap 132 | 7156 | X1344.0625 | X1341.625 |
| Wide at gap 133 | 7157 | X1343.0625 | X1341.125 |

The 1,264 frame comparisons grant later zero-speed east
corrections and an unbraked final foot. The signed east
reset costs at least 12 pixels of cap pace even with the
relaxed walking clamp and instant skid. A west-side stop
at the source can leave at most X1340.9375 because the
left-side probe sees the pipe first from the next column.
A first deep-foot stop follows a descent across the shallow
band, so a full cap step from outside right-foot reach can
leave at most X1333.4375 after the west correction. Normal
dry descent has at most five integer Y pixels per update,
including fractional carry, and cannot skip Y128–132.

With instant legal footing at the earliest possible frame
7151, the fastest granted ordinary jump first becomes
nonascending on 7161. The clear tile rows above the pipe
supply no earlier head interruption. Leaving the top
westward before returning still crosses the same foot
edge, and the cap cannot reach the east edge by 7160.
No qualifying terrain-braking replay was admitted.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E491-four-two-wide-terrain-brake
python3 -B "$experiment/brake.py" | diff -u "$experiment/evidence.json" -
```
