# E236 · Measure three public DJ Incendration warps movies

The R000 reference reaches the calibrated displayed axe
on 17,868 and completes the ending on 18,757. Compare the
three original public user files below, beginning with the
17,862-row human theory movie. Input length, author-reported
RTA and the displayed axe each describe a different event.
Use the displayed event at the same original-start convention
as E001. The [human theory upload](https://tasvideos.org/UserFiles/Info/68410246126700593)
describes a distinct first room in 8-4.

| Order | Movie | Input rows |
| --- | --- | ---: |
| 1 | [SMB1 human theory TAS](https://tasvideos.org/UserFiles/Info/68410246126700593) | 17,862 |
| 2 | [SMB1 new warps TAS](https://tasvideos.org/UserFiles/Info/75351461061927446) | 17,868 |
| 3 | [my first full any% TAS](https://tasvideos.org/UserFiles/Info/68182789037457453) | 17,866 |

## Fixed comparison

Pin each downloaded gzip and the exact decompressed author
FM2 in `compare.py`. Check the FM2 author and rerecord headers,
stock PRG+CHR checksum, NTSC, original PPU, standard pad
layout and absence of a savestate. Each original uses only
ordinary input command rows and player 1. Use E182's
existing idle-port adaptation for the timing driver. It
enables port 2 and adds only neutral input there. Every
other header, each command, each player-one mask, and the
input row order stay byte-for-byte intact.

For each movie run one serial pinned FCEUX 2.8.0 replay
from power-on on the repository's verified stock NTSC PRG0
ROM through 20,000 updates. Use the existing
`scripts/measure_timing.lua` read-only timing observer.
Check Lua start at zero, axe handler and victory on the same
game update, the visual one-frame disappearance in the
calibrated axe images and the later ending check.
Use the existing neutral continuation after the movie ends.

Use E182's exact playable-level, warp and pipe predicates
to record major section starts, the 1-2 World 4 pipe,
4-2 source pipe, playable warp room and World 8 pipe,
the eight playable levels, the five 8-4 room starts,
the three 8-4 pipe latches and the displayed finish.
Compare both absolute frames and elapsed room/section
durations against the pinned R000 calibration trace.
A missing comparable point warrants checking the actual
area transition in the trace.

**Conditional unchanged-author replay.** If an adapted
movie completes the ending and displays the axe before
17,868, immediately report the provisional result and
run that exact unchanged author FM2 once through the
same 20,000-update horizon in pinned FCEUX. FCEUX opens
the original one-port file directly and uses the original
timing Lua. The Python driver uses the separately checked
row metadata to accept the original layout. Compare the
two movies' measured events, displayed image sequence,
section checkpoints, trace hashes and late ending. Inspect
verified route boundaries and category eligibility before
considering a separate promotion.

```sh
python3 experiments/E236-dj-public-warps-comparison/compare.py check
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E236-dj-public-warps-comparison/compare.py run human
python3 experiments/E236-dj-public-warps-comparison/compare.py report human
```

Use the same `run` command for `remake` and `first`, in
order and one at a time. For a qualifying movie only, use
`bare` in place of `run` with the same environment and name.
Use `report all` to reproduce the completed comparison.

Exact source FM2s stay under `local/reference/`. Adapted
FM2s, traces and full timing images stay under the ignored
`local/experiments/E236/` directory.
