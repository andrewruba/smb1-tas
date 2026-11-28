# E256 — Carry different acceleration phases through two early 1-1 stair jumps

R000 starts playable 1-2 on 2486 and finishes at the displayed axe on
17,868. E235 reaches the castle on 1414 and writes the six-interval
timer on 1817. The earlier ending needs the X3267 castle probe on
1413 and the timer by 1816 for a possible 2465 start. A distinct
direct flag grab can also earn the actual ending comparison.

## Starting state and hypothesis

Use E164's original-start `early-stair-floor.fm2` through 1217.
The pinned FCEUX state is X2996.5625/Y48, grounded with raw and
cached speed 40, facing left and moving right, force 96, vertical
position fraction 96 and A released. E248's longer second jumps
begin on 1227. Two earlier takeoffs retain running pace and may
create new descents at Y151 or Y152 on 1278, between the saved
approaches and the flag base.

Prepare with Left+B on 1221 and Right+B+A on 1222–1229, or use
Left+B on 1222 and Right+B+A on 1223–1229. Use Right+B on other
updates through 1278. For each family remove Right from the first
0–31 updates beginning on 1240, preserving B. Opposing airborne
friction can retain the running cap while changing force by 56
modulo 256. Observe the actual 1278 states, then use Left on
1279–1281 and neutral on 1282 as a diagnostic of the approach.
`CheckForJumping` selects the arc from cached speed. `DoFootCheck`
and `HandleClimbing` distinguish a deep foot correction from the
narrow flag-shaft contact. Preserve the stock command rows, original
controller 2 and simultaneous directions.

## Bounded scout and contact comparison

Run the 64 fixed schedules through 1282 with the standard bounded
native V2 harness from 1217. Include direct and restored controls.
Check the pinned parent movie and archived trace hashes. Record the
actual states on 1278, 1281 and 1282. Deduplicate exact poses and
compare them with the existing E164 and E248 coverage.

Use the E127/E167 contact model through 1289, with the E235
grounded-state treatment and checked reachability cut. Cover the
observed roots by height with at most 24 million moves and one
million live states per height, up to 48 million moves total.
Preserve incomplete groups explicitly. Verify the model against its
existing original-start controls and replay the leading flag paths
or a new descent witness if no modeled path meets the flag target.
Use up to six changed continuation movies through 2520 to observe
the direct grab, castle, timer and playable 1-2. Independently
replay the strongest changed outcome in pinned NTSC/original-PPU
FCEUX from power-on. Any earlier playable 1-2 earns a complete
retimed replay through the calibrated axe and ending. Keep bulk
logs and unused `.fm2` files under ignored `local/experiments/E256/`.

## Additional earlier launches into the known contact heights

Two other launches are projected to reach the known Y149 and Y150
contact heights with a left-facing running pose. Check both for exact
movement states absent from E235 and E248 before treating them as
new contact roots.

The first uses fresh Right+B+A on 1218–1228 from the verified 1217
support, then Right+B. The second uses the original E164 movie
through 1212, substitutes B alone on 1213–1216, inherits the parent
on 1217–1219, uses Left+B on 1220 and holds Right+B+A on 1221–1229.
The four coasts are on the measured airborne cap and change force
before the grounded preparation. Use Right+B after each jump until
the same 32 coasting-phase and flag-approach schedules in the first
comparison. Run the 64 added schedules from 1212 through 1282, with
direct and restored controls. Retain only new observed states through
the same contact and timing checks. Apply the existing per-height
limits and raise the combined model cap across all four approaches
to 96 million movements.
