# E572 · Launch earlier from the E311 source-route lift

R000 is the timing reference. E311's capped gap-132
route first rides the moving lift on 6992. It jumps
on 7012, bumps the vine on 7025, and takes the correct
47/0 pipe on 7161. E428 checks 7011–7013. E446 and
E522 check different true lift heights and movement lines.
Test earlier launches on the fast E311 lift while
retaining its existing position and camera at the source.

At cap the rightward position predicts the first possible
vine head column on 7024, one update before the retained
birth. Earlier movement cannot exceed cap on the vertical
lift. The distinct opportunity here is a real one-update
vine or shore contact phase, or a fractional force phase
with the same dry X, on a route that already latches on
7161. Verify whether either change affects the actor
occupancy or whole-pixel step on the earlier Down.

## Bounds

1. Authenticate E311's original-start NES trace and E559's
   matching prefix, correct source and earlier wrong-room
   attempt. Verify the first true lift support, the stocked
   head probe and original X1024 vine. On 7004–7010 try fresh
   A for 8–18 updates. Use Right+B otherwise through 7038 and
   keep the exact inherited P1 from 7039. Measure cap and
   camera, vine date, first real shore foot and X1352 plant
   check through 7085. Allow 77 changed tapes and 14,000
   native advances. Keep the original fast route unchanged.
2. Follow up to four distinct actual cap vine or grounded
   shore phases using E559's known full continuation,
   retaining the ordinary footage through the source.
   Prefer an earlier vine birth, then first cap shore date
   and a different physical object state. On the strongest
   actual phase try up to three consecutive released Right
   updates at airborne raw 40 before 7038, changing neither A
   nor B. Verify each inherited motion phase, track actors
   and compare real source feet and cap through 7155.
   Compare at most seven changed movies and 9,000 native
   advances in the continuation batch.
3. Compare ordinary exact braking through 7160 and 7161 from
   each real source floor, up to one million model checks.
   A genuine new sixteenth, or different actor occupancy at
   the 7160 check, earns an original-start FCEUX replay. An
   earlier real vine or shore contact that carries all the
   way to the comparable 7161 entry also qualifies.
   A matching physical foot can use the same E559 brake.
   Try at most two power-on movies. Verify intended 47/0
   rather than only a temporary latch. World 8 by 7710,
   playable 8-1 by 7912 and the calibrated displayed axe
   decide any timing gain.

Preserve the second controller, every FM2 command and both
opposing directions. Keep bulk observations under ignored
`local/experiments/E572/`.

## Results

The 77 lift inputs produce 12 vine contacts on **7024**,
the first possible head-column update at full pace.
Two plant-free cap phases survive the prescribed near-pipe
continuation. A10 on 7009 reaches the vine at
**X1016/Y73 on 7024** and first stands on dry shore on
**7052 at X1086/Y176**. This advances the vine by one
update and shore support by two versus E311 while keeping
the same running position and 132-pixel camera gap.

The five source continuations all reproduce the inherited
actor inventory on 7155. The three short Right releases
change the source-foot force from 20 to 48, 76 or 104 at
the same **X1333.4375/Y128 on 7151**. The four exact
grounded comparisons take **58,446** checks. The leading
brake ties E559 at X1347.125 on 7159 and X1348.0625 on
7160. No actual state reaches the zero-scroll 7160 gate.

The [retained route](candidates/earlier-lift-source.fm2)
uses A10 on 7009 and keeps A+B without Right on 7010.
Pinned FCEUX from power-on matches all 149 leading
native observations. Its actual 7161 Down is at
**X1348.9375**, camera X1216, with zero saved scroll.
It holds 47/0 and starts the intended room on 7236.

Moving Down to 7160 in the same route saves +1 scroll
at camera X1216. The original-start comparison reaches
camera X1218 on 7162 and changes the destination to
66/8. The two bounded native jobs use 21,548 updates
including controls. The earlier lift contact carries to
a correct 7161 entry and saves no frame rule.

```sh
set -o pipefail
experiment=experiments/E572-four-two-remake-early-lift-vine
python3 -B "$experiment/lift_vine.py" --pin | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/lift_vine.py" --csv | diff -u "$experiment/results.csv" -
```

[Evidence](evidence.json) · [Lift trial rows](results.csv)
