# E251 — Transfer the two no-Left+Right openings of 8-4

R000 starts playable 8-4 on 15223, enters the first pipe on 15747,
and reaches playable room two on 15917. Look for a correct first-pipe
entry on 15746 or an earlier correct room-two start. Follow any earlier
arrival through the displayed axe before changing the benchmark.

## Saved observations and hypothesis

The E125 staircase model excludes an earlier ordinary pipe position
from the sampled R000 entrance. E076 and E027 also bound a gain from
the moving platform's eastward phase. The four-page maze loop subtracts
1024 pixels from the camera and player, and the block buffer repeats
every 512 pixels. Thus the world X1300 threshold before the loop and
X276 afterward refer to the same two foot tiles. E238's earlier X816
pipe returns to room one.

In the public [#6456 submission](https://tasvideos.org/6456S),
zdoroviy_antony describes a distinct opening acceleration sequence and
a first-room time one frame behind R000. E063 archived a different
Maru no-Left+Right movie with the same reported total. Measure the
actual timing, then check whether either route carries a different
early or late movement state that R000 can use. The near-term test is
the actual room transition, including its duration. The movements and
loading state must be measured separately.

## Fixed original-start and transfer comparisons

Use the untouched original controller-1 rows from #6456 (the exact
public archive), the E063 Maru donor, and R000. The shared E182 adapter
fills only the empty second-controller column with neutral. Verify
the source hashes and measure both donors through the calibrated axe
and ending with the pinned NTSC/original-PPU FCEUX setup. Record the
4-2 warp, 8-4 entrance, correct first pipe and first room-two control.

Branch after R000 row 15223. Align each donor by its measured playable
8-4 start. Test the original whole first-room input, and swaps between
the donor and R000 at elapsed 4, 8, 16, 24, 32, 40, 52, 80, and 180.
Test both directions of each swap. The donor range ends at its first
correct pipe latch. Deduplicate identical policies and preserve all
original R000 commands and controller-2 rows. Use the bounded V2
harness, at most 38 changed entries plus the baseline and restore
controls, through frame 15935. Capture the staircase, maze and loading
checkpoints. Replay the leading changed transfer in pinned FCEUX
from power-on. Retiming from an earlier room-two start would require a
full original-start replay to the calibrated axe. Large traces and
unselected movies stay under `local/experiments/E251/`.

## Independent pipe input

The fixed transfers inherited each donor's Down timing or R000's later
Down row. Repeat the distinct changed paths with one early Down request
on either 15746 or 15747. Independently test Down alone and Right+B+Down
because the latter loses Down on grounded updates but retains it in
air. Include the same four variants on unmodified R000. Keep other
rows as captured through the original transfer. The second batch is
bounded to 156 changed episodes plus direct and restored controls and
the same horizon. This distinguishes a late recorded button press from
an actual position or height shortfall.

## Verified results

| Original-start movie | X on 15263 | Correct pipe | Playable room two | Displayed axe |
| --- | ---: | ---: | ---: | ---: |
| R000 | 90.0625 | 15747 | 15917 | 17868 |
| zdoroviy_antony #6456 | 87.875 | 15748 | 15918 | 17882 |
| Maru | 87.875 | 15748 | 15918 | 17882 |

Both donors first control on 15223 at X40/Y80 and zero speed. On 15263
both are at running cap and Y124. R000 is at Y76. Moving through the
first pipe takes 170 updates in all three movies at the two observed
interval phases. The #6456 route also reaches the World 8 pipe on 7722,
later than E122's 7711 witness.

The 31 fixed transfers reach room two on 15918 in six cases. Across
116 distinct additional Down histories, 24 arrive on 15918, two edited
R000 inputs tie 15917, and the other 90 do not qualify by 15935. On 15746
the closest transferred pose with effective Down reaches X272.5/Y96.
The [early Down control](candidates/early-down-control.fm2) reaches
X273.5625/Y96 on that same update in pinned FCEUX, **2.4375 pixels
short** of X276. It enters on 15747 and completes in 17,868 displayed
frames. The three finish images match E001 byte for byte.

The [leading changed transfer](candidates/donor-transfer.fm2) keeps
R000's first 180 updates, then uses Maru's route through the pipe.
Pinned FCEUX verifies the 15748 latch and 15918 section start. The
inherited continuation does not reach the axe by 19000. Neither donor
opening or pipe transfer earned an earlier split, within these fixed
inputs and horizons.

```sh
mkdir -p local/experiments/E251
curl --fail --location 'https://tasvideos.org/6456S?handler=Download' \
  --output local/experiments/E251/6456S.download
export QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy
python3 -B experiments/E251-eight-four-no-opposite-opening/opening_donors.py measure
python3 -B experiments/E251-eight-four-no-opposite-opening/opening_donors.py replay
python3 -B experiments/E251-eight-four-no-opposite-opening/opening_donors.py replay-down
python3 -B experiments/E251-eight-four-no-opposite-opening/opening_donors.py verify
python3 -B scripts/measure_timing.py --limit 19000 \
  --movie experiments/E251-eight-four-no-opposite-opening/candidates/early-down-control.fm2 \
  --out local/experiments/E251/early-down-control-001
python3 -B experiments/E251-eight-four-no-opposite-opening/opening_donors.py report \
  | diff -u experiments/E251-eight-four-no-opposite-opening/evidence.json -
```

The Maru input and neutral-controller adapter are documented in
[E063](../E063-fish-room-camera-recross/README.md#frozen-native-pilot).
The report checks the calibrated R000 trace in its E001 directory.
[Compact evidence](evidence.json) · [Result rows](results.csv)
