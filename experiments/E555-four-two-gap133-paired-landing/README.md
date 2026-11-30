# E555 · Check paired prelanding inputs on the gap-133 route

R000 is the scoring reference. E552's plant-free gap-133
route enters 47/0 on 7168. Its actual earlier Down goes
from X1347.0 on 7166 to X1348.0 at raw 16 on 7167,
saving +1 scroll. The camera keeps moving during pipe
descent and changes the destination to 66/8. Reducing
the terminal step by one sixteenth would also miss the
pipe if the preceding X stayed the same. A successful
ordinary zero-scroll latch needs integer X1348 or X1349
before and after Down.

E552 tested one neutral, B-only or Left+B update just
before landing. Input pairs can retain a distinct three-row
force and facing phase. Measure those phases on both actual
E552 tall-jump roots. Use the stock dry ground recurrence
and keep position in sixteenths throughout.

## Bounds

1. Authenticate E552's 7167/68 original-start FCEUX
   comparisons, both distinct capped tall-jump arrivals,
   and the single-edit archive controls. Match the loaded
   source terrain and actor clearance. From the last
   three controller updates through each normal first
   landing (7156–7158 or 7157–7159), compare all eight
   ordinary horizontal/B masks per update, including
   simultaneous directions. Leave A released and return
   to Right+B. Allow at most 512 native tapes per root
   and 22,000 total advances. End four updates after
   each original landing and require a true plant-free
   47/0 footing at gap 133.
2. Deduplicate by actual first supported frame, X, and full
   E289 movement tuple. For each real state verify at least
   two unchanged grounded updates before applying the same
   brake recurrence through 7167. Keep exact horizontal
   force, cached speed, facing, moving direction and timer.
   Compare with the nine earlier single-row origins, using
   at most two million model checks. If no exact entry is
   reached, use the same recurrence with at most two pixels
   of hypothetical extra position only to measure the
   smallest remaining shortfall. Report that as a diagnostic
   and preserve the earliest actual positive-scroll control.
3. Pin one earlier real qualifying entry in local FCEUX
   from original start. Verify zero saved scroll and 47/0
   through descent, and measure intended room control.
   Only a correct pipe by 7160, World 8 by 7710, playable
   8-1 by 7912 and a calibrated earlier displayed axe
   can score the project timing objective.

Preserve both controller ports, FM2 commands and opposing
directions. Keep bulk observations in ignored
`local/experiments/E555/`.

## Results

All **1,024** triplets retain a plant-free gap-133
source footing on the inherited landing dates. Of those,
552 keep full position at first support. The two native
jobs use **21,507** updates and produce **31 distinct
ground starts**, including all nine measured E552 single
edits. Two grounded validation updates per accepted tape
match horizontal force, motion and whole-pixel scroll.

The exact model checks **10,859** movements with actual
position and finds no valid latch by 7167. A separate
**96,868**-check diagnostic allows at most two additional
pixels at the terminal row. The closest plan still needs
**13/16 pixel** more before Down to enter with zero saved
scroll. Its best starting phase ties the original E552
7158 position and movement tuple, even with three earlier
Right-only updates.

The authenticated early E552 replay remains the measured
positive-scroll comparison. Down on 7167 reaches X1348.0
at raw 16 and saves +1. That saved scroll changes the
destination to 66/8 on 7170. The paired and three-row
preparations establish no earlier intended latch or frame
rule. [E552 entry replays](../E552-four-two-gap133-vine-source/README.md)

```sh
set -o pipefail
experiment=experiments/E555-four-two-gap133-paired-landing
python3 -B "$experiment/landing.py" --pin | diff -u "$experiment/evidence.json" -
```

[Evidence](evidence.json)
