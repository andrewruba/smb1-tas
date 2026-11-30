# E609 · Carry left facing off the tall-pipe lip

R000 is the displayed-axe timing reference. E606's
earlier tall-plant clearance reaches X1275.1875/Y64
at raw 24 on 7131. It accelerates to raw 26 on the
last supported update, then leaves the pipe facing
right. It reaches running cap on 7148 at gap 117.
The 7133 walk-off could use Left+B to keep facing
left. A short left brake can retain cached speed
25 and the airborne running class. The following
Right+B then uses doubled acceleration until the
next support. This experiment changes the last
grounded steering and the runoff. It inherits the
verified jump duration and does not add a jump.

A few slower E606 plant clearances reach a real
Y112 support at X1295–1303 on 7145–7150. Compare
their exact optimistic cap reach to the earliest
pipe-entry preparation, X1348 before zero-scroll
Down on 7160. Also measure the faster runaway route
at the source, where its narrower camera gap can
erase a lead.

## Bounds

1. Authenticate the earlier E606 original-start replay
   and both archived clearance batches, the tall and
   last-brick tiles and the verified movement code.
   Record first and last Y64 support and actual
   direction, force and cached speed. For every
   observed Y112 last-brick support, compute the
   generous constant-cap X bound through 7159.
2. From the 14 real E606 early plant clearances, keep
   their exact controller history through the renewed
   Y64 support. Compare Left+B on the first runoff
   update, one update earlier when still supported,
   Left+Right+B on the runoff update, and Left+B on
   the runoff followed by B alone. Return to Right+B
   afterward. Skip any edit that would precede the
   measured support. Allow 56 changed controller
   movies and 13,500 native advances through 7160.
   Inspect actual grounded state before the change,
   walk-off facing and cached speed, cap date, X and
   gap at a common pre-source comparison, and which
   source contact survives. Require live engine, intended
   47/0 and camera no farther east than X1216 for a
   useful lead.
3. Pin at most one new actual lead from original start.
   If a route reaches a real safe mouth by 7160,
   check an independent Down through complete descent
   and the intended room. Check World 8 by 7710,
   playable 8-1 by 7912 and the calibrated displayed
   axe before scoring a frame-rule gain.

Preserve FM2 commands, controller two and both
opposing direction pairs. Keep full traces in ignored
`local/experiments/E609/`.

## Results

The 55 distinct movies use 13,152 native advances.
The [retained input movie](candidates/tall-lip-facing.fm2)
changes only frame **7133** of E606's earlier
clearance, from Right+B to Left+B. It spends
1/16 pixel on the runoff and keeps raw/cache 25
with force 112 and left facing. Airborne Right+B
then reaches raw 40 on **7142**, six updates earlier
than E606. By 7148 the route is **2.5 pixels ahead**,
equal to one update of full-speed travel. It keeps
the 117-pixel camera separation and retains the full
local lead on 7154.

| Checkpoint | E606 X | E609 X | E609 raw / camera |
| --- | ---: | ---: | ---: |
| Last supported row, 7132 | 1276.8125 | 1276.8125 | 26 / 1159 |
| Runoff, 7133 | 1278.4375 | 1278.375 | 25 / 1161 |
| Both at running cap, 7148 | 1309.875 | 1312.375 | 40 / 1195 |
| Before the source side contact, 7154 | 1324.875 | 1327.375 | 40 / 1210 |
| Source deadline, 7160 | 1330.375 | 1330.5625 | 2 / 1215 |

The new line reaches the side on 7156, one update
earlier, at X1331.375/Y138 after correction. The second
side correction reduces the lead to 3/16 pixel by 7160.
It keeps 47/0 at camera X1215, with Y155 and no source
foot. All 108 samples match original-start FCEUX.

The eleven inherited last-brick feet could reach at
most X1330.5 on 7159 even with an immediate running
cap. Twenty changed movies reach a true Y112 brick
foot. Their strongest comparable ceiling is X1326.3125.
No tested input produces a safe mouth by 7160 or a
new frame-rule result.

[Compact evidence](evidence.json) · [Comparison rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E609-four-two-tall-runoff-facing
python3 -B "$experiment/runoff.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/runoff.py" --csv | diff -u "$experiment/results.csv" -
```
