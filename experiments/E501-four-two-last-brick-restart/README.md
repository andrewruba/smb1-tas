# E501 · Screen earlier camera holds at the last 4-2 brick

R000 is the full-run reference. The intended 47/0 source must
latch by 7160, followed by the World 8 pipe by 7710 and playable
8-1 by 7912. E495 preserves the 61/16-pixel shore lead and removes
the source plant. It runs at gap 122 until the camera exceeds
1216 on 7148. E490 tests the return to the far brick from E136's
different approach. E494 bounds an isolated west reset near the
source itself. Test an earlier hold on or just before the last
brick from the pinned plant-free running line.

## Starting state and bounds

Use [E495's plant-free cap](../E495-four-two-gap-122-vine/candidates/plant-free-cap.fm2)
and its original-start FCEUX trace in `local/experiments/E495`.
Authenticate the ROM, FCEUX, control trace and local disassembly.
Branch after 7094 from X1205.9375/Y112, raw 40, camera 1083.
Verify the loaded X1280–1311 strip, normal scrolling and the
uninterrupted running reference. Read `ScrollHandler`,
`MovePlayerHorizontally`, `X_Physics`, `DoFootCheck`, and
`ImpedePlayerMove` before screening.

1. Bound the first ordinary brick reset within incoming X1266
   to X1314, covering the nearby side and downward foot probes.
   Grant raw 40 through the first contact, a simultaneous free
   eastward pixel at that reset, and a force byte of 255 on each
   reset. From zero, allow 456 force units per update and raw
   speed up to 40. For every subsequent update, also allow an
   unconstrained ordinary reset in either direction. An east
   correction permits at most one pixel of net east motion
   because the signed movement must be nonpositive. A west
   correction permits the maximum running step less one pixel.
   Ignore geometry, camera growth, the blocked update and the
   final Down input in this pace bound. Evaluate every compatible
   first-reset date through 7159. This covers dry movement and
   ordinary terrain corrections, with no platform or actor
   displacement granted. Without a reset or external motion,
   positive whole-pixel movement at gap 122 advances the camera
   equally. Backward movement can reduce that gap.
2. For a measured control, use 40 short tall-pipe launch schedules
   across fresh A dates 7095–7098 and 9–18 held updates. Screen
   native observations around the last brick on 7116–7142.
   Record actual earlier resets separately from trials that only
   touch an upper support or pass above it. Select at most three
   distinct useful far-brick approached states and apply one-to-
   three-update Left+B, Left+Right+B, or B-only pulses around the
   relevant support or collision date. Retain the A bit from the
   underlying launch. Compare at most 135 additional controller
   tapes and 43,000 total NES updates across both stages. Keep
   stage 2 apart from any controlled source-foot restart at X1332.
3. An ordinary new camera hold earns a local comparison of actual
   retained pace and separation. Pin a useful real state from
   original start if found. A real expected 47/0 mouth earns an
   effective Down test and independently verified downstream
   splits. Keep both controllers and FM2 commands intact. Bulk
   traces stay under ignored `local/experiments/E501/`.

## Results

The authenticated terrain has solid tiles at X1280 and X1296
in row Y144 and air at X1312. Starting with the full running
line, the relaxed model checks 41 possible first-reset dates
and 732 reacceleration and repeat-correction states. Its best
arrival is **X1345.8125 on 7160**, which is **35/16 pixels short**
of the source mouth. It allows an initial correction east even
after the full rightward step and subsequent corrections with no
vertical, camera or button restrictions. This rules out buying
the needed camera hold through a first ordinary reset at this
brick from the E495 origin. A separate actor or platform move
falls outside that comparison.

The 40 short tall-jump checks find two grounded observations on
the last brick. Fresh A15 on 7095 gives **X1308.4375/Y112/raw 40**
at camera X1186 on 7135. The unchanged E495 jump passes the same
X at Y84. The [new support movie](candidates/last-brick-support.fm2)
matches all 49 native RAM samples in pinned original-start FCEUX.
No X1352 plant appears during the replay.

Three distinct departure states feed all 135 brief brake or coast
trials. They produce 90 grounded brick samples, no local resets,
and no gap above 122. The best safe source pose still ties
X1338.4375 at camera X1216 on 7147. Both native batches complete
26,539 NES advances and match the restored baseline. A separate
short jump reaches gap 127 on the earlier tall pipe at X1245.1875
on 7126, with raw 16. It stalls there and earns no source continuation.
No earlier intended source or playable 8-1 split is established.

```sh
experiment=experiments/E501-four-two-last-brick-restart
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie "$experiment/candidates/last-brick-support.fm2" \
  --out local/experiments/E501/fceux-last-brick-support --start 7094 --end 7163
set -o pipefail
python3 -B "$experiment/restart.py" | diff -u "$experiment/evidence.json" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
