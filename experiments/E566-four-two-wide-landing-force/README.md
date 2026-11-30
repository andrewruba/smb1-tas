# E566 · Carry capped force into the wider source-pipe footing

R000 is the timing baseline. The E289 wide route enters 47/0 on
7161 at camera X1215. The E435 brake keeps another whole pixel at
the latch and reaches X1347.9375 at raw 19 on 7159. E557 checked
these two measured footings and E559 changed only a pair of inputs
in the last descent. Compare the same wider running line with
earlier capped coasts and the two actual landing controls. The
desired setup reaches integer X1348 before Down on 7160 while
leaving zero saved scroll and keeping the camera at X1216 or less.

Stock `LRAir` skips horizontal friction when neither horizontal
direction is held. Capped coasts can change the fraction that
survives a steep-to-shallow landing without losing pace. The
ground brake then reads that force, facing, cache and running
timer. The actual source feet and destination must still agree
with the verified cartridge.

## Bounds

1. Authenticate the E559 native-compatible E289 transfer and
   the original-start E289 cap observations. Pin a fresh
   original-start control from 7067 through 7153, comparing
   the prior E559 physical window. Select the latest 63
   eligible airborne Right updates up to 7150. Require
   unchanged speed 40, dry motion, right facing and a
   four-aligned force cycle. Preserve A and B while omitting
   Right on the newest zero to 63 eligible updates, then
   try the inherited 7151 landing input or Right+B. Include
   the two matched endpoint controls. Allow up to 128 changed
   histories and 21,000 native updates through 7153.
2. Score only the measured shallow Y128 feet on 7151, with
   clean sides, correct destination, no source Piranha and
   camera gap 133. Compare all exact ordinary brakes and
   zero-scroll Down through 7161 from distinct movement
   roots. Use the E557 preentry ranking at camera X1215
   and X1216, separately. Keep previous E435 and E557
   measurements as comparators. Allow eight million checks
   and the existing per-root layer limits.
3. Pin a real earlier entry or a new strongest preceding
   position or speed under either camera ceiling. Preserve
   source 47/0 through descent and measure intended-room
   control through 7240. If a real candidate gains a timing
   update, check the World 8 latch by 7710, playable 8-1 by
   7912 and calibrated displayed axe from original start.
   Keep both controller ports, every FM2 command, opposing
   directions and ignored bulk work under local E566.

### Measure the missing position at 7160

If the actual force sweep produces no earlier latch, repeat
the ground brake through 7160 with E289's diagnostic allowance
of up to two extra pixels before Down. Use up to eight million
additional checks. Compare the smallest position allowance
over all measured footings with E424's favorable route bound.
Record the added position as hypothetical.

## Results

The 128 native movies take **15,925** advances with the
restored control. They realize all 64 four-aligned
prelanding phases and land on 7151 as planned. In the
native-compatible transfer, omitting Right on 7150 and
keeping the original landing choice reproduces E435's
physical X1332.9375/Y128, force 48 and gap 133. Together
the inputs give **121 distinct ground states**. All
256 checked ground updates match the brake recurrence.

The two camera ceilings take **2,984,928** movement
checks. Both earliest entries still fall on 7161.
At camera X1215, 99 measured starts admit that date
and the best path ties E557. At camera X1216, 101 do
and the best ties E435 at X1347.9375/raw 19 on 7159
and X1349.9375/raw 15 on the successful Down. None
improves the known preparation, so no extra entry
movie qualifies for an original-start replay.

The two-pixel diagnostic takes another **387,585**
checks. The smallest required position gain is
**18/16 pixel** on the six-coast Right+B landing
phase, agreeing with E424's favorable bound for the
wider route. The limit accounts for getting the speed
low enough before Down as well as reaching integer
X1348. The wider force variation alone leaves the
source frame and 4-2 rule unchanged.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E566-four-two-wide-landing-force
python3 -B "$experiment/landing_force.py" | diff -u "$experiment/evidence.json" -
```
