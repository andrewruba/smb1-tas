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
