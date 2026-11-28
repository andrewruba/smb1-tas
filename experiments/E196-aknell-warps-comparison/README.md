# E196 · Compare Aknell's public 17,868-row warps movie

R000 finishes on 17,868 displayed frames. E182 independently measured
three other public movies and found no earlier comparable playable
split. Aknell's [public user file](https://tasvideos.org/UserFiles/Info/638402414833450012)
has 17,868 input rows and a different input sequence in every section.
The file's reported time alone does not establish its displayed finish,
room timing, or route differences.

## Fixed comparison

Use the exact author-uploaded January 2024 original-start FM2. Check
the input file hash, original ROM checksum, NTSC flag and row count.
Reuse E182's adaptation that enables an idle second controller for
the timing program while preserving controller 1, original commands
and all row positions. Keep the fetched and adapted movies under
ignored `local/` directories. Change no gameplay inputs.

Use one pinned FCEUX run from power-on through 20,000 frames on the
original NTSC PRG0 game and original PPU. Compare against the archived
R000 timing trace using the E182 predicates. Score the correct 4-2
source pipe, the World 8 pipe, all comparable playable section
starts, all five 8-4 room durations, and the calibrated displayed axe
with ending completion. Compare 4-2 approach position and camera on
6843, 7100 and 7152 if World 4-2 starts on the same frame. An earlier
split or shorter room requires analysis of the exact input history
before defining a separate route transfer.

```sh
python3 experiments/E196-aknell-warps-comparison/compare.py prepare
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 scripts/measure_timing.py --limit 20000 \
  --movie local/experiments/E196/aknell.fm2 --out local/experiments/E196/aknell-001
python3 experiments/E196-aknell-warps-comparison/compare.py report
```

Save the official download under
`local/reference/aknell-warps-638402414833450012.fm2`. The raw
download, emulator trace, and timing images stay local.

## Verified result

Pinned FCEUX completes the movie from power-on. The axe handler
runs on 17,867, the playfield sprites disappear on 17,868 and
return on 17,869, and the ending check passes on 18,757.
The displayed finish ties R000 at 17,868.

| Movie | World 4 pipe | 4-2 source pipe | Warp room | World 8 pipe | Playable 8-1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| R000 | 3766 | 7172 | 7247 | 7723 | 7933 |
| Aknell | 3772 | 7179 | 7254 | 7731 | 7933 |

All eight playable-level starts and all five elapsed 8-4
rooms tie R000. The matched timing shows no earlier room to
transfer from this movie. The 4-2 approach on 7152 is
X1301.625 at raw 40 with 132 integer camera pixels.
E122 has X1335.4375 at the same checkpoint.
[Compact evidence](evidence.json) pins the split trace,
timing report, and three inspected axe images.

```sh
python3 experiments/E196-aknell-warps-comparison/compare.py report \
  | diff -u experiments/E196-aknell-warps-comparison/evidence.json -
```
