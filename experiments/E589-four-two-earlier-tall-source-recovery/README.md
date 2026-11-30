# E589 · Carry the earlier tall footing into the faster source line

R000 is the displayed-axe reference. E511 reaches Y64
on the tall pipe on 7106 at X1236.375 and raw 40. E512's
plant-free route has 3/16 more X at the same running pace
and camera gap 123. Its other near and tall jumps produce
deep source contacts on 7144–7145. E515 varies launches
from Y112 and checks a return from the Y144 body footing
on 7148. E584 moves the first contact to 7153 on a slower
gap-132 route. Try the earlier Y64 structure on the faster
actual line and see whether a different first contact can
hold the camera and allow an earlier shallow-foot return.

Ordinary scroll precedes the foot and side probes. A deep
foot can stop raw speed and refresh the side timer. The
next update reads the retained directional collision bits.
Use E515's first-blocked-update allowance separately from
the actual short directions and later shallow recapture.

## Bounds

1. Authenticate E511's early-tall and E512's fast source
   original-start files plus their verified stock game
   code. Confirm both original cap lines, the tall-pipe
   support column, and the absent X1352 source plant.
   From E512's actual 7052 dry shore try E511's A17 on
   7053 and A14 on 7084. Compare the real 7106 footing
   and E511's A2 from 7107 against the graft. From the
   same start try A1–10, A12/A14/A16/A19/A24/A28 on each
   of 7107–7110 and one run-off with no third jump. Keep
   Right+B otherwise. Allow 65 changed tapes and 15,000
   native advances through 7163. Measure actual tall-plant
   clearances, first source masks, Y144 support and pace.
2. Retain at most three distinct actual camera-safe first
   stops on 7144–7145, favoring earliest body-row access
   and X before correction. Test all pairs of Right+B,
   Left+B, Left+Right+B and B-only actions immediately
   after those stops, followed by normal Right+B. Use
   their exact source approach prefixes and independently
   match the inherited samples. Allow up to 48 tapes and
   13,000 native advances. Measure clean support, the
   blocked update, X and no-scroll camera. Compare with
   the E515 allowance without assigning any free offset
   to the physical state.
3. From at most two actual safe body footings earlier
   than E515's 7148 foot, try A1/A2 on the next update
   with either horizontal direction, both together or
   neither, with B. Allow 16 replay tapes and 10,000
   advances through 7176. A useful earlier body or
   shallow footing, or a real 47/0 mouth, earns one
   original-start FCEUX replay. Score a true frame-rule
   gain only with an intended source by 7160, World 8
   by 7710, playable 8-1 by 7912 and calibrated axe.

Preserve both controller ports, FM2 commands and simultaneous
directions. Keep bulk output under ignored `local/experiments/E589/`.

## Results

All 65 graft tapes reach true Y64 support on **7106** at
**X1236.5625**, raw 40 and gap 123. This carries E512's
3/16-pixel lead into the earlier E511 jump sequence. The
A2 control then preserves the same 3/16 continuously,
lands at the source on 7145, and reaches X1339.0625 at
camera X1216 on 7147. It ties E512's safe X and keeps the
source plant absent.

Of the grafts, 48 clear the tall plant through 7120.
Two first stops occur on 7144 and 26 on 7145. Accounting
for the blocked update, even favorable later movement
reaches at most X1346.5625 from a 7144 stop and
**X1347.1875 from a 7145 stop** before the terminal
foot check on 7160. The strongest stop is still 13/16
pixel short, before charging for the actual return height.

Thirteen graft controls touch the Y144 body on 7147 and
get pushed west of the first foot column on that update.
The 48 paired pad trials produce 12 stronger Y144 floors
on 7147 where a support foot stays over the body, plus
four edge contacts on the same update. Sixteen immediate hops from the
two retained body phases produce eight clear shallow
returns on 7164 and eight on 7165. The three native
batches take 36,375 advances with restored controls.

The [original-start replay](candidates/earlier-tall-source.fm2)
uses A1 on 7107, Left+B on 7146–7147, and a fresh
Left+Right+B+A on 7148. FCEUX matches all 71 native
samples from 7106 through 7176. The first Left update
reverses the deep correction and reaches X1334 on 7146.
The second lands on Y144 at X1333 on 7147 with camera
X1211 and timer 16. The early rehop returns to Y128 on
**7164 at X1338.375**, raw 13 and camera X1211, one update
earlier and 1/16 pixel farther east than E515's measured
first shallow return. On the common 7165 checkpoint it
is 14/16 pixel farther east. On **7160** it is still in
the air at X1335.5/Y122, and none of the measured holds
supplies a camera-safe mouth. The frame rule remains open.

[Compact evidence](evidence.json) · [Native results](results.csv)

```sh
set -o pipefail
experiment=experiments/E589-four-two-earlier-tall-source-recovery
python3 -B "$experiment/early_source.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/early_source.py" --csv | diff -u "$experiment/results.csv" -
```
