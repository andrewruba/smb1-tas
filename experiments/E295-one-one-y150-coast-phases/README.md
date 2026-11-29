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

## Results

Native playback reproduces all 64 acceleration phases at the same
X3134.0625/Y126 and raw/cache 40 on 1272. The 27 coast-root layouts use
at most 26 coasts, and the 37 run-root layouts use at most 36. Both
restored controls and the unchanged layouts match their archived traces.

The six-update model matches all 768 archived E293 steering samples.
The 4,096 histories give 2,166 distinct approaches. Of those, 78 match
E293's covered states and none exactly matches E248. The contact arm
completes all 5,184,946 advances through 1289 from the 2,088 remaining
poses, with at most 60,773 states in a layer. It yields 13 direct contact
classes. The strongest improves the E293 castle position by 1/16 pixel.

The [retained Y150 movie](candidates/right-facing-y150-contact.fm2)
coasts on 1217–1222 from the E293 coast root, preserving B and A.
Its f1272 remainder is zero. It uses Right+B on 1273–1275, then Left+B
on 1276–1278 and reaches X3148.75/Y150, raw/cache 38, facing and moving
right. The native replay matches the modeled approach and takes the
direct rightward Y164 grab at X3161.4375 on 1288 with clock 370.
X3266.75 on 1413 is a quarter pixel short of the castle probe, tying
E235 and E258. The castle task starts on 1414, the timer writes on 1817
and playable 1-2 starts on 2486. Pinned FCEUX from power-on matches all
26 shared full-RAM samples through 2520. No earlier split qualifies.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
for stage in check phases model timing; do
  python3 -B experiments/E295-one-one-y150-coast-phases/phases.py "$stage"
done
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E295-one-one-y150-coast-phases/phases.py verify
python3 -B experiments/E295-one-one-y150-coast-phases/phases.py report \
  | diff -u experiments/E295-one-one-y150-coast-phases/evidence.json -
```
