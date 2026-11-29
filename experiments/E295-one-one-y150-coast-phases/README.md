# E295 · Carry all acceleration phases into the 1-1 Y150 descent

The [E293 Y150 descent](../E293-one-one-direct-stair-low-descent/README.md)
uses a running jump from the Y64 stair and reaches X3149.0625 with
raw and cached speed 40 on 1278. E293 searched two starting horizontal
remainders and found direct contacts from Y150 in its model. The
equivalent tested Y149 grab ties playable 1-2 at 2486 and is 5/16 pixel
short of the 1413 castle probe. E235 and E258 are 1/4 pixel short. The
earlier ordinary ending needs the six-interval timer by 1816 and actual
playable 1-2 by 2465. Any section gain must survive the calibrated
full-run replay from R000's 17,868-frame displayed-axe benchmark.

## Fixed phase preparation

Use the exact E293 `coast-y150` and `run-y150` movies after 1216, each
right-facing, airborne at X2994.0625/Y59 and raw/cache 40. The saved
1272 poses have X3134.0625/Y126 and remainders 88 and 76. Remove Right
from the first 0–56 updates in 1217–1272, preserving B and the entire
A hold. `JumpSwimSub` skips horizontal friction without a direction,
and `X_Physics` and `ImposeFriction` advance the running remainder by
228 on Right at cap (`prg.asm` 4755–4796 and 4988–5148). Each coasting
update therefore changes the endpoint remainder by +28 modulo 256.
Select the shortest coast for each of the 64 distinct remainders on
1272, preferring the coast parent for any tie. Replay 64 explicit
schedules, including two unchanged input layouts, in the native V2
harness. With both default and restored comparisons the ceiling is
6,240 advances. Compare the measured endpoint and unchanged controls
with the E293 archives. Preserve the two-port prefixes and command rows.

## Bounded approach and flag comparison

Apply the checked E127/E167 movement calculation to each measured phase.
Compare Right+B and Left+B on each of 1273–1278 with A released. This
gives exactly 4,096 approach histories or 8,064 model updates before
deduplication. Validate the recurrence against both saved E293 Y150
steering runs. Deduplicate exact poses on 1278 against those runs and
the E248 archive. Use the E127/E167 contact calculation and its permissive
reachability cut through 1289. Limit the single Y150 arm to 12 million
advances and 750,000 live states, reporting any incomplete layer. Scope
the comparison to Y150 because E293 produced the same leading class at
Y149 and E258 already tested wider right-facing Y149 preparations.

Select up to three distinct modeled leaders. Prioritize timer 1816 or
earlier, altered direct heights and earlier grabs, retaining the best
rightward timing projection if none qualifies. Reconstruct the full
movies from the retained phases and the modeled inputs. Replay through
2520 from the common R000 prefix through 1048, with stock and restored
controls and no more than 9,880 native advances. Compare the approach,
shaft, direct-engine state, X and collision on 1413, castle task and
timer write, and actual playable 1-2. Independently replay the strongest
changed result from power-on in pinned FCEUX and compare captured RAM.
Any earlier playable split earns a retimed full run through the E001
calibrated displayed axe and ending. Keep bulk files under
`local/experiments/E295/` and use the ROM and emulators in `toolchain.json`.
