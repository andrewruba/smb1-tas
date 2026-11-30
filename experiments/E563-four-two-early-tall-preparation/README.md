# E563 · Prepare the fastest 4-2 source before the tall-pipe rehop

R000 is the displayed-axe reference. E559 reaches
X1347.125 on 7159 and enters the intended 47/0 pipe
on 7161 with zero saved scroll. Its matched Down on
7160 starts in integer X1347 and crosses to X1348,
saving one whole pixel. E306 and E332 bound the
ordinary final approach. E559 begins at the 7114
tall-pipe top and steers only on the last two air
updates. Go back to the E311 ledge on 7100 at
X1206/Y112/raw 40. A real different first jump
or earlier coast can change the force and fraction
together on arrival at the source.

## Bounds

1. Authenticate E311 and E559 original-start FCEUX
   traces, verify their shared inputs through 7114,
   and inspect the stock `CheckForJumping`,
   `DoFootCheck`, `X_Physics` and `LRAir` branches.
   From the actual 7100 floor, compare first launch
   on 7101 or 7102 with A held for 4–9 updates.
   On the launch use B, Right+B, Left+B or
   Left+Right+B with A. Keep Right+B on the other
   updates and make no second jump in this stage.
   Record first tall-pipe Y64 support after the
   chosen fresh A. Allow 48 changed histories and
   8,200 native advances through 7115.
2. Select at most three distinct real tall supports
   on 7112–7115 at raw 39–40 and gap at least 132.
   Prefer a new supported date, then the greatest
   X at each date and a new physical force phase.
   Freshly rehop on the update after the actual
   support with A7 or A9. In separate histories
   either keep normal direction, release Right
   on one of 7123, 7129, 7135 or 7141, or use
   Left on one of 7125, 7131, 7137 or 7143.
   Preserve B and A on the timed air edit. Freeze
   E559's last two airborne controls. Observe
   through 7155. Allow 54 histories and 25,000
   native advances. Compare real source support,
   pace, camera and X1352 plant allocation.
3. From each distinct live dry source support on
   7150–7152, match two actual grounded movement
   updates. Apply E557's exact X and camera brake
   with real force, facing and fraction through
   7160 and 7161. Allow two million model checks
   at camera X1216 or earlier. Compare the
   strongest actual 7159 preparation and save a
   genuinely earlier zero-scroll latch if found.
   Replay at most one best qualifying or distinctive
   phase in native and pinned original-start FCEUX
   through 7240. Keep a same-date route only for a
   new useful movement or support. True timing
   improvement requires an intended source by
   7160, World 8 by 7710, playable 8-1 by 7912
   and the calibrated original-start displayed axe.

Preserve the second controller, FM2 commands and
opposing directions. Keep bulk work under ignored
`local/experiments/E563/`.

### Combine timed coasts on the best deeper phase

The individual coasts in the first descent screen
repeat the same force effect whenever they stay at
running cap. Use the strongest actual deeper
preparation, the 7101 Left launch plus Left on
7131. Confirm that 7137–7143 is still airborne at
cap. Release Right on the last two through seven
of those updates, retaining A and B. Keep both
final air rows unchanged. Allow six native movies
and 8,000 advances through 7155. Feed the measured
new source floors into the same two-million-check
brake comparison. Use at most one additional
original-start replay if this changes the best
usable actual position or latch.

## Results

The 48 first-jump changes produce 16 actual tall
supports and six distinct motion states. The
earliest support stays on 7114. The 7102 launch
first reaches the tall top on 7115. None of its
tested rehops reaches a qualifying dry source
foot. The other two selected preparations supply
36 live shallow landings, all on 7151, and
match 72 subsequent dry movement updates.

The strongest new actual sequence uses Left+B+A
on 7101 for the first input of its A6 jump. It
reaches **X1240.9375/Y64 on 7114** at raw 40.
Its A7 rehop and Left on 7131 reach the shallow
source on **7151 at X1333.3125/raw40/force104**.
The E559 reference has X1333.4375/raw40/force20
on that update. The new brake ties E559 at
**X1347.125/raw17 on 7159** and **X1348.0625/raw15
on 7160**. Original-start FCEUX matches all 141
shared samples, accepts zero-scroll Down on
**7161** and retains the intended room on
**7236**. The identical position and timing
keep the different-force witness local at
`local/experiments/E563/actual-source/candidates/source.fm2`.

The six timed coast groups keep X and raw 40
through 7143 and add six measured floor states.
Five consecutive coasts recover **1/16 pixel**
of source-foot position on the same deeper
prefix, reaching X1333.375/raw40/force244 on
7151. Its legal 7161 brake still ties E559 at
X1347.125 on 7159. The combined comparison
covers all 12 measured floor states in 174,677
checks. No physical phase qualifies for
zero-scroll Down on 7160. All native batches,
including the verified actual continuation, use
46,339 advances.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E563-four-two-early-tall-preparation
python3 -B "$experiment/prepare.py" | diff -u "$experiment/evidence.json" -
```
