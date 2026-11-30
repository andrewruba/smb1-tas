# E484 · Retune the first shelf with the wider 4-2 camera

R000 is the full-run reference. E435 carries its E286 wider line
to X1347.9375 at the end of 7159. The actual early Down sample
moves 17/16 pixel and saves +2 scroll. E306 and E424 grant free
ordinary ground/air movement and legal support from this route
on 7142 or 6843. Both bound a zero-scroll entry on 7160 at
X1346.875. The remaining margin is 18/16 pixels on the ordinary
wide approach. Faster unbraked near-mouth X alone will leave too
much speed on the Down update.

E286 carries the double-nudge exit to X563 at raw 40 on 6843 with
133 integer camera pixels. E437 independently varies consecutive
launch inputs on the E311 route at gap 132. E349 searches the
shared early floor and prunes positions below the full
X564.125 timing screen. This experiment selects the measured wide
exit and lowers its position screen to a single playable
sixteenth of lead through the first shelf.

## Bounds

1. Authenticate the E286 power-on FM2 and pinned samples through
   6843. Start after 6809 at X488.5/Y105, raw 18, force 176,
   facing 3, camera X361 and side timer 5. Check the E349 dry
   movement, terrain probes and camera recurrence against all
   34 inherited updates through 6843.
2. Search all effective Left/Right/B directions in air and
   the effective ground controls including Up+Down, with
   independent A and preserved prior-A state. Keep allowable
   terrain contacts, distinct movement, X/Y, camera and hold
   state. Use the verified static shelf tiles and record
   changed head contacts and departures separately. Prune
   only when the optimistic pace is below X563.0625 at
   6843, or fewer than 132 camera pixels are possible then
   at raw 40. Allow up to eight million model advances and
   300,000 live poses per layer. Report any incomplete layer.
   If the late state has no surviving lead, use the same
   threshold from the measured second nudge on 6798 at
   X481.5625/Y124, raw zero, force 208 and side timer 16.
   This couples the wall exit and the launch in the same
   history. Allow another eight million model advances
   and the same width. Match all 45 original-start updates.
   For any excluded mutable-head transition, keep the
   controller history to the first such contact. A small
   Mario brick bump changes the block and vertical speed.
   On the contact update grant its projected X plus a full
   eastward correction and keep the incoming raw speed.
   Use the relaxed cap bound for all subsequent updates.
   If that can still reach the single-sixteenth target,
   replay up to three distinct first contacts from power-on
   through 6843 with the original suffix after the contact.
   These use an additional 20,529 FCEUX advances at most.
3. Replay up to three actual model leaders from power-on
   in pinned FCEUX through 6843. Retain a witness for an
   increase over the 133-gap control or a 132-gap carry
   above E311's X563.5. X564.125 at cap and 132 or more
   integer camera pixels qualifies for a source continuation
   allowing at most four power-on trials through 7245. Verify
   47/0 throughout descent, World 8 by 7710, playable 8-1 by
   7912 and the calibrated displayed axe if reached. Keep
   both ports and the FM2 command bytes. Bulk output stays
   under ignored `local/experiments/E484/`.

## Results

The E435 early-Down archive authenticates the X1347.9375
approach and the **+2** saved scroll on 7160. Destination
47/0 changes to 66/8 on 7162. The earlier X threshold
needs an actual displacement gain before or through the
brake, along with a no-scroll Down.

The 6809 shelf arm completes 15,608 advances and the 6798
double-nudge arm completes 89,952 advances. The dry model
matches all 34 and 45 inherited updates. Both frontiers
empty on 6821 at the X563.0625 checkpoint cut, with
97 and 868 retained poses in their largest layers.

Reconstructing the 864 head-contact transitions in the
earlier arm leaves two first-contact groups with enough
optimistic pace. Both selected controller movies replay
from power-on with all 15 precontact movement updates
matching. They bump the brick at **X496/Y80** on 6814.
The observed tile changes from `$52` to `$23`, and
the bump ends the rise at Y77 and raw horizontal 24.
Both movies first stand on the shelf on 6828.

| 6814 contact X | First floor | X on 6843 | Raw speed | Camera gap |
| ---: | ---: | ---: | ---: | ---: |
| 495.5 | 6828 | 546.6875 | 38 | 133 |
| 494.9375 | 6828 | 546.125 | 38 | 132 |

From these two observed bumps, verified empty foot-probe
rows and the four-pixel maximum fall bound keep Mario
airborne at walking cap for at least nine more updates.
Granting full running speed immediately upon possible
support leaves the faster bump at or west of **X559**
on 6843. This bound covers dry motion from the two measured
post-bump states. No candidate qualified for an earlier
source or split replay.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E484-four-two-wide-shelf-subpixels
python3 -B "$experiment/shelf.py" --pin | diff -u "$experiment/evidence.json" -
```
