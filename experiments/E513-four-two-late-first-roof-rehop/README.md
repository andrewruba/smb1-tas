# E513 · Rehop from a later first 4-2 warp roof landing

R000 is the 17,868-frame timing reference. E122's intended 47/0
entry on 7161 reaches the World 8 pipe on 7711 and playable
8-1 on 7933. A correct World 8 latch by 7710 can catch playable
8-1 on 7912. E486 bounds movement after the measured right-pipe
supports. E497 tests delayed second jumps from a measured A8
roof reland. E421 bounds later **first** Y32 roof supports with
ordinary ground steering to the east lip. A longer jump from
the actual stair could create a different first-contact Y
fraction or horizontal force for a fresh jump on that roof.

Start from E310's pinned X727.0625/Y64 tread on 7534, at raw
40. Its preserved 7161 source supplies the same entrance. Use
verified `CheckForJumping`, `JumpSwimSub`, `DoFootCheck` and
`DoPlayerSideCheck`, and check whether a longer original stair
jump banks running pace at a different support rather than
assuming it clears the upper treads.

## Bounds

1. Authenticate the E310 full original-start inputs and pinned
   trace. Match the source prefix and all inherited states at
   the staircase and warp lock. With Right+B held, start A on
   7535–7539 and hold it for 16–32 updates. Compare 85 native
   tapes and their restored control through 7597 with at most
   14,000 native advances. Record the first dry Y32 roof
   support, X, raw and cached speed, facing, both fractions,
   and the 7596 warp state. Preserve both ports and FM2 commands.
2. Keep each different measured first Y32 support from 7570 or
   later at raw 40 and the ordinary capped X. Reuse the E356
   relaxed descending gate and E469 exact falling order. Try
   a fresh running jump one or two updates after the first
   support. Before a two-update delay, compare all effective
   ordinary ground direction and B controls. Try every held
   A profile admitted by the relaxed gate. Record granted and
   measured positions separately. Compare at most eight million
   relaxed and backward checks and eight million exact movement
   checks, with 150,000 states per layer and 120 seconds. Report
   any incomplete cohort.
3. Pin a genuinely different later first-contact witness from
   power-on in FCEUX. A qualifying return earns a real 7710
   Down test in the warp room and verification of playable
   8-1 on 7912 and the calibrated displayed axe. Keep bulk
   data under ignored `local/experiments/E513/`.

## Results

All **85** changed stair jumps reach a first Y32 roof support.
The native batch takes 13,015 updates including the restored
control. All 5,355 compared changed motion updates match the
ordered model. There are **65** different late first roof poses
at raw 40 and the cap-line X, dated 7570–7586. They retain 12
stored Y fractions. All 65 still activate the correct warp on
7596 with camera X770.

The [pinned first-contact tape](candidates/late-first-roof.fm2)
uses fresh A on 7535 for 18 updates. It reaches its first roof
on **7570 at X817.0625/Y32**, raw 40, east facing, force 220 and
stored Y fraction 200. Original-start FCEUX matches all **64**
full-RAM native samples. Warp activation remains on 7596 at
X882.0625 with camera X770.

The fresh-jump comparison covers dates 7571–7588 and all **127**
relaxed eligible launch and hold combinations. It completes
**3,406,661** relaxed and backward checks and **7,453,240** exact
moves. The descent comparison admits 67,710 X and motion pairs.
Of those, 2,730 reach their exact motion's farthest X. The
remaining positions are favorable grants. None reaches the
first-pipe-height gate with enough remaining movement for the
actual 7710 World 8 mouth. A pipe or full-run replay does not
qualify. This result covers a fresh running jump one or two
updates after the measured late first roof support.

[Compact evidence](evidence.json) · [Measured roof phases](results.csv)

```sh
set -o pipefail
experiment=experiments/E513-four-two-late-first-roof-rehop
mkdir -p local/experiments/E513
python3 -B "$experiment/late_roof.py" --pin > local/experiments/E513/full.json
python3 -B "$experiment/late_roof.py" --report | diff -u "$experiment/evidence.json" -
```
