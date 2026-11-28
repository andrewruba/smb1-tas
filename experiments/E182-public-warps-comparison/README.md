# E182 · Measure three public warps movies at comparable section boundaries

R000 finishes at 17,868 displayed frames. E122's verified 4-2 route reaches
the World 8 pipe one update after the earlier conditional boundary. In 8-4
individual frames can survive through the finish. A viewer's total or a
movie's raw row count can hide room gains, route differences and neutral
ending input. Compare three public single-player warps movies at the same
playable sections and calibrated event as R000.

## Fixed observations

Replay [DJ_Incendration's 17,868-row movie](https://tasvideos.org/UserFiles/Info/72467714410344781),
[flamexx's 2025 movie](https://tasvideos.org/UserFiles/Info/638803295557458382),
and [cpt32's 2025 movie](https://tasvideos.org/UserFiles/Info/638793576281100478).
DJ_Incendration describes different routes at the end of 1-2, in 4-2 and in
8-2. flamexx describes replacing the 4-2 clip and changing 8-2 and 8-4.
The third movie is a separate close-running comparison. Compare these
claims with the actual original-start timing. No alternate sections are
assumed to be faster before these replays.

All three public files declare NES NTSC and the PRG+CHR checksum of the
locally verified unmodified game. [prepare.py](prepare.py) checks each file's
hash, accepts only the absent second-port layout and enables an idle second
pad for the existing timing verifier. It preserves every player-one input,
command row, other header and input row count. The originals and adapted
movies stay in ignored directories. Use one serial FCEUX 2.8.0 run per movie
from power-on with original PPU, through 20,000 completed frames. R000 uses
the existing original-start E001 calibration trace. This experiment does
not change controller-one inputs or add a route transfer trial.

Measure all playable levels on the shared warps route, the correct 4-2
source-pipe latch, playable warp room and World 8 pipe, all five playable
8-4 rooms, and the calibrated displayed axe with completion. Look for an
earlier in-level event and a shorter elapsed split from the corresponding
playable start. Treat a missing or wrong area as a distinct observation.
If an elapsed lead appears, inspect the specific input and position history
and its predecessor before specifying a bounded transfer. An unmodified
donor comparison alone does not establish transfer to R000.

```sh
python3 experiments/E182-public-warps-comparison/prepare.py
for name in dj-incendration flamexx cpt32; do
  QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
    python3 scripts/measure_timing.py --limit 20000 \
    --movie "local/experiments/E182/$name.fm2" --out "local/experiments/E182/$name-001"
done
```

## Verified results

All three movies complete from power-on. The calibrated one-frame loss of
playfield sprites is visible at 17,869 for DJ_Incendration, 17,872 for
flamexx and 17,884 for cpt32. Sprites are visible on the adjacent frames
in all three replays, and the late ending check completes. Relative to
R000, the calibrated finishes are 1, 4 and 16 frames later. The posted
input counts remain 17,868, 18,392 and 17,885 respectively.

| Movie | 1-2 World 4 pipe | 4-2 source pipe | World 8 pipe | Playable 8-3 | Five 8-4 rooms elapsed | Displayed axe |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| R000 | 3766 | 7172 | 7723 | 13122 | 694 / 437 / 365 / 870 / 279 | 17868 |
| DJ_Incendration | 3769 | 7173 | 7726 | 13123 | 694 / 437 / 365 / 870 / 279 | 17869 |
| flamexx | 3768 | 7169 | 7721 | 13122 | 695 / 437 / 368 / 870 / 279 | 17872 |
| cpt32 | 3775 | 7173 | 7730 | 13122 | 695 / 442 / 372 / 873 / 279 | 17884 |

No donor advances a comparable playable split or shortens an elapsed
8-4 room. DJ_Incendration's first later playable level is 8-3 on 13123.
It retains that frame difference through the displayed axe. flamexx
reaches the 4-2 source pipe and warp room three frames ahead of R000;
the World 8 pipe stays two frames ahead before the 8-1 boundary absorbs
the lead. E122's verified source and World 8 pipe entries on 7161 and
7711 are earlier still.

At frame 7100 flamexx has X1201, raw speed 40 and 132 integer pixels of
camera separation. The late hop briefly slows to raw 39, and the route
reaches X1327.875 on 7152 while keeping that separation. Granting cap on
all 52 updates would reach X1331, still 5.625 pixels below E122's
necessary X1336.625 checkpoint for the earlier grounded latch. A repair
limited to speed on this late approach therefore cannot supply the target.

The [compact comparison](evidence.json) records the original and adapted
input checksums, exact playable predicates' first matches, elapsed
differences, finish events and hashes of the inspected endpoint images.
Download originals from the three referenced author pages and keep them
under `local/reference/` as `<name>-warps-<id>.fm2`. The response body
may arrive gzip-compressed. Verify the compact comparison after replay:

```sh
python3 experiments/E182-public-warps-comparison/catalog.py \
  | diff -u experiments/E182-public-warps-comparison/evidence.json -
```
