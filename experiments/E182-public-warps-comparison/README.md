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
