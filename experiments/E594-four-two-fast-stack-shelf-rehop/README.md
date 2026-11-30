# E594 · Rehop from the fast stacked-brick bridge

R000 is the displayed-axe reference. E480's
original-start route reaches the second Y112
brick at X865.0625 on 6961. It already has
raw 40 and 131 camera pixels, and reaches
X917.5625 on 6982. It steps off the shelf,
lands on the moving lift on 6990 and reaches
dry shore on 7019. E441 gets a faster lift
from the distinct Y176 thin-strip approach.
E480 and E509 compare the first launch after
the stacked-brick hold. Test a fresh A from
the measured second shelf at full speed.

The stock platform procedure checks vertical
overlap before sides. A shallow descending
overlap can stand on the lift and change the
vertical and force phase that reaches shore.
An earlier shore with uninterrupted cap
would keep the useful position envelope.

## Bounds

1. Authenticate E480's retained original-start
   replay and E441's fast shore. Open only
   the actual second-brick Y112 support on
   6961, with the retained E480 prefix.
   Use one fresh A on 6962, 6964, 6966,
   6974, 6976 or 6978, held for 1, 3,
   5, 7 or 10 updates. Keep Right+B
   throughout and inherit controller 2
   and movie commands verbatim. Remove
   the later 7012 A interval in these
   comparisons. Include one Right+B-only
   control to isolate that removal. Allow
   31 changed movies, 10,500 native
   advances and one restored control
   through 7055.
2. Observe actual cap X, camera gap and
   vertical phase on 6980, 6982, 7044 and
   7050. Measure the first supported lift
   row and live dry shore separately. A
   useful outcome is a surviving faster
   cap, a wider gap with useful source
   pace, or an earlier actual shore or
   lift phase at the matched capped X.
   Pin at most one representative useful
   outcome from the original start.
3. A new useful lift phase supported on
   the preceding update may use the
   known E481 A24 vine input on 7005,
   or one neighboring supported A date,
   with the E481 near and tall suffix
   through 7163. Allow two native movies
   and 8,200 advances. Compare the vine,
   source plant, exact pace and safe
   mouth foot. An earlier correct source
   needs destination 47/0 through descent,
   then World 8 by 7710, playable 8-1 by
   7912 and the calibrated displayed axe.

Preserve opposing directions. Keep bulk
observations under ignored
`local/experiments/E594/`.

### Check the measured source force after the earlier lift

The 6962 A1 followed by the 7005 vine jump
reproduces the early source approach with
the same cap position and different horizontal
force. Compare only its actual 7146 descent
using E481's ordered collision and braking
model. Match the actual 7146–7160 dry routine
and loaded pipe terrain before screening
at the stock X1216 camera ceiling. Allow
six million ordered movements. If a
mouth qualifies, verify the actual controller
sequence and correct 47/0 descent from the
original start before scoring it.

## Results

All 31 changed histories keep E480's
full running cap and 131 camera pixels
through 7055. Nineteen make observed
lift support. Every history eventually
reaches dry shore under the tested
forward suffix. Removing the inherited
late A by itself leaves the lift and
shore dates unchanged.

Five fresh shelf jumps reach shore
earlier than E480. The best date is
**7015**, tied by A10 on 6966 and
**A3 on 6976**. The latter bypasses
the lift, reaches dry ground at
X1000.0625 and changes only three
early A rows in the matched forward
comparison. The original-start FCEUX
trace matches all 95 native samples
for the [retained movie](candidates/second-brick-rehop.fm2).

| Route | X on 6982 | First lift | Dry shore | X on 7044 | X on 7050 |
| --- | ---: | ---: | ---: | ---: | ---: |
| E441 thin strip | 917.75 | 6987 | 7019 | 1072.75 | 1087.75 |
| E480 stacked run | 917.5625 | 6990 | 7019 | 1072.5625 | 1087.5625 |
| E594 A3 on 6976 | 917.5625 | | 7015 | 1072.5625 | 1087.5625 |
| E594 A1 on 6962 | 917.5625 | 6988 | 7019 | 1072.5625 | 1087.5625 |

The separate **6962 A1** reaches the
lift two updates earlier than E480.
Its 7005 vine graft retains the
plant-free approach and reaches the
source top on 7148 at X1332.5625,
raw 40 and camera X1201. Its actual
7146 force is 216, up from 204 in E481
at the same X and camera. The 7006
graft misses the vine and loses pace.

The ordered comparison authenticates
all 14 dry movement updates through
7160 from the new 7146 source origin.
In **4,785,922** ordered movements, its
greatest safe shallow support is
X1347.9375 on 7155 at camera X1216,
still **1/16 pixel short** of the
mouth. The two native batches use
17,832 advances. The retained gain is
earlier shore support at the same pace
and gap. No source or frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E594-four-two-fast-stack-shelf-rehop
python3 -B "$experiment/rehop.py" | diff -u "$experiment/evidence.json" -
```
