# E137 · Reach the inner 4-2 wall corner on an earlier jump

R000 is the 17,868-displayed-frame record. E122 enters the
4-2 source pipe on 7161. A correct entry by 7160 could put
the World 8 pipe on 7710 and playable 8-1 on the earlier
interval. Measure both the real transition and full displayed
finish before claiming a gain.

## Earlier first foot contact

E128 varied later directions from the existing 6773
launch and tied the widest E122 setup. E121's 6772 family
used an initial coast followed by a consecutive Left
brake. Test two different launch dates and a separated
brake across the low corner where X+13/Y+24 can stop Mario
before his head clears the obstacle. A valid path needs
to stay west of X467 while Y≥120 before continuing inward.

From the pinned [E122 phase-3 approach](../E122-four-two-facing-clip-exit/candidates/phase3-approach.fm2)
consume through 6769. B stays held. The source model
supplies these exact two controller schedules. A hold is
eleven updates from the listed fresh launch.

| Launch | Horizontal controls before the first recovery |
| --- | --- |
| 6771 | Left 6770, Right 6771–6779, Left 6780–6782, Right 6783–6787 |
| 6772 | Original 6770, Left 6771, neutral 6772–6775, Left 6776–6778, neutral 6779–6780, Left 6781, Right 6782–6786, neutral 6787–6788 |

The ordinary horizontal and vertical arithmetic predicts
X466.9375/Y121 one update before the side sample clears,
then X474.4375/Y118 before the first descending foot check.
For the earlier launch that check is on 6787, and for the
later launch on 6788. The predicted inward correction
sequence gives X480.375/Y128 on 6794 or 6795. The recovery
estimate carries running pace to X568.8125 or X566.3125
on 6843 with separation 132. These collision and camera
values require replay. The optimistic ordinary source
position gate is X564.125 with separation at least 132.

## Bounded native screen

For each launch use an A hold of 10, 11, or 12. Independently
try Left, Right or neutral on 6779–6781. Independently
coast or press Right on the final two updates through the
modeled first foot contact. Include each exact witness above.
After that contact use two Left+B updates, then B-only for
five. Use Left+Right+B for a grounded preparation, then
A+B. Continue with the wider E122 inputs retimed two or
one updates earlier according to the launch. Preserve the
original reset commands and controller 2.

Run through 6843, at most 648 parameter combinations before
identical controller schedules are removed, plus a direct
and restored control. Maximum 54,869 native advances.
Observe actual first stop, low and upper floor, raw speed,
and camera separation. A candidate passing the position
and separation gate earns a separate transfer attempt and
a pinned original-start replay. Bulk output goes under
ignored `local/experiments/E137/`.

### One earlier standalone witness

Add one fixed 6770 launch to the screen. Omit Right on
6753–6754 and 6763–6766 in the phase-3 movie, retaining A
and B. The source recurrence keeps raw 40 and predicts
force 228 on 6768. Use Left+B on 6769, then Right+B+A
on 6770–6780, Right+B on 6781–6784, B on 6785–6786,
Left+B on 6787–6788, and B on 6789–6793. Use both
directions with B on 6794 and A+B on 6795, then copy
the wider route three updates earlier. The projected
critical side sample is at integer X478 on 6793.
It needs the preceding subpixel setup to attach.

The common branch moves to 6752. With this single extra
history and the same two controls, the total ceiling is
65,993 native advances through 6843.

## Early-launch result and head-clearance constraint

The 649 changed histories and restoration check complete.
None reaches the defined lower or upper clip floor. In the
exact 6771 and 6772 schedules, horizontal X initially
matches the prediction but the jump turns downward early.
The earlier rising head samples the X448–463 brick at
Y144–159. Small Mario's head uses X+8/Y+18. At the
first relevant Y140 update integer X must be at least
456 to avoid this brick on an ordinary eastward pass.

The fastest measured starting X through 6771 is 435.5625.
Even eight immediate full-speed updates only reach
455.5625 on 6779. E121's verified faster opening is already
on this cap line from 6636. A departure on 6772 or earlier
needs another interaction or a different vertical profile
to change the head sample. The projected early corner
heights did not include this observed contact.

## Screen all early directions on the verified 6773 height

Use the verified wider E122 movie through 6772, at
X438.0625/Y176 with positive raw speed 40 and facing
left. Use its eleven-update A profile and observed
vertical coordinates through 6789. For each update
enumerate Left, Right, and neutral. In this positive
airborne region Left+Right gives Right precedence as
long as the prior right side is clear. Hold B and check
all possible starting force bytes as a source relaxation.
The arithmetic never changes emulator state.

Reject a head collision, solid foot contact or right-side
speed reset before the first descending clip foot on 6789.
The loaded block buffer and exact probe adders set these
conditions. Compare all positions, speed, and force
against the real wider parent first. Score pre-contact
X and stored force at the first foot on 6789. Evaluate at
most 500,000 states per layer and 15 million transitions.
An improved pre-contact X earns a finite controller
replay only when its starting force is attained by an
observed input prefix. This bounds the fixed-date,
fixed-height approach and its early footprint.

## Verified result

Pinned FCEUX verifies the [6771 witness](candidates/earlier-head-contact.fm2)
from power-on. On 6777 it is at X450.5/Y144 with raw Y
speed −4. On 6778 it is at X453/Y140 with raw Y speed
zero. The head probe is inside the X448 brick column.
On 6785 it hits the right wall at Y153. All 32 overlapping
full-RAM samples match native playback.

The clearance calculation matches all 17 wider-parent
updates. Across 1,635,600 direction and force transitions
it identifies 79,208 distinct pre-contact states. The
best is X473.6875, matching the wider parent. The
source screen permits all 256 input force values, even
values without a controller witness. No stronger
pre-contact position earns a transfer trial. This result
covers the positive-speed approach on the observed
6773 jump height.

No source pipe, World 8 transition or displayed finish
improved in these bounds. See the [compact evidence](evidence.json).

```sh
python3 experiments/E137-four-two-earlier-corner/scout.py
python3 experiments/E137-four-two-earlier-corner/clearance.py
cp experiments/E137-four-two-earlier-corner/candidates/earlier-head-contact.fm2 local/experiments/E137/head.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E137/head.fm2 --out local/experiments/E137/fceux-head-001 --start 6769 --end 6843
python3 experiments/E137-four-two-earlier-corner/catalog.py
```
