# E321 · Measure flamexx's earlier 4-2 routes

R000 enters playable 4-2 on 6584, playable 8-1 on 7933 and reaches
the displayed axe on 17,868. The E311 remake's correct source pipe
on 7161 and World 8 pipe on 7711 are the local benchmarks. The
conditional earlier targets are 7160 and 7710, with actual playable
8-1 determining whether the prior interval was reached.

E182 measured the later 2025 flamexx submission. Its author says
that file replaced an earlier 4-2 clip with the top clip. The two
earlier warps movies and a 4-2 playaround are publicly available
from the same author. Their different controller lines could
provide a useful position and camera setup even if their own
playable split is later. The local comparison has not measured
these three files. [Author's file list](https://tasvideos.org/UserFiles/ForUser/flamexx)

## Fixed original-start comparison

Use the exact [first warps](https://tasvideos.org/UserFiles/Info/638629760429116761),
[second warps](https://tasvideos.org/UserFiles/Info/638633158955810547)
and [4-2 playaround](https://tasvideos.org/UserFiles/Info/638785291617034370)
movies. Pin their published input counts and raw hashes. They
declare NTSC PRG0 and have no savestate. Reuse the E182 neutral
second-port adapter, preserving all commands and first-pad rows.
There are three serial original-start FCEUX 2.8.0 replays with the
verified ROM and original PPU. Observe frames 6450–8150 for each
warps movie and 6450–9500 for the playaround, at most 25,800
emulated updates total. Keep downloaded files, adapted movies
and raw traces in ignored local directories.

Identify normal playable 4-2, source pipe, intended warp-room
control, World 8 pipe and playable 8-1 from game state. Compare
both actual frame numbers and elapsed updates from each original
4-2 start. Read the actual movement, camera and destination on the
four relative checkpoints that correspond to R000 frames 6843,
6982, 7142 and 7152. Track whether an earlier or deeper corrected
contact creates an X/separation pairing absent from the measured
E311 route or the E320 approach. A route that starts on a later
interval can still supply a valid elapsed-time donor. An observed
earlier playable split warrants calibrated full-run timing from
power-on. A promising measured input segment warrants a separately
defined transfer to the project prefix. This comparison itself
tests only the three published input histories.

## Verified results

All three movies complete their planned observation windows from
power-on. The first two source entries hold camera X1216 and zero
saved scroll with destination 47/0. Both reach the correct warp.

| Movie | Playable 4-2 | Source pipe | World 8 pipe | Playable 8-1 |
| --- | ---: | ---: | ---: | ---: |
| E311 remake | 6584 | 7161 | 7711 | 7933 |
| flamexx first warps | 6605 | 7200 | 7765 | 7975 |
| flamexx second warps | 6584 | 7176 | 7727 | 7933 |
| flamexx 4-2 playaround | 6584 | — | — | — |

After aligning the start, the two warps movies take 595 and 592
updates to enter the source pipe, versus 577 for E311. Both follow
the lower floor at the elapsed checkpoint equivalent to 6843.
They keep 132 integer camera pixels at X532.5625 and X532.8125,
trailing E311 by 30.9375 and 30.6875 pixels. Both still trail at
the approach checkpoint corresponding to 7152. The playaround
keeps 128 pixels at the running 6982 checkpoint and never enters
the source pipe through 9500. None of these three recorded lines
supplies a faster source or usable pace and camera pairing for a
transfer. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E321-four-two-flamexx-earlier-routes/compare.py prepare
python3 -B experiments/E321-four-two-flamexx-earlier-routes/compare.py run
python3 -B experiments/E321-four-two-flamexx-earlier-routes/compare.py report \
  | diff -u experiments/E321-four-two-flamexx-earlier-routes/evidence.json -
```
