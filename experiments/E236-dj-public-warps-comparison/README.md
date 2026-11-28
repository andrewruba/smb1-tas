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

## Verified timing

All three movies complete from power-on. The endpoint
images show the one-frame disappearance of the playfield
sprites on each displayed axe frame, with the sprites
visible on both neighboring frames. No movie improves
the displayed finish, so the conditional unchanged-author
replay is unused.

| Movie | Source latch | Warp room control | World 8 latch | Playable 8-1 | Axe handler | Displayed axe | Ending |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R000 | 7172 | 7247 | 7723 | 7933 | 17867 | 17868 | 18757 |
| Human theory | 7169 | 7244 | 7731 | 7933 | 17882 | 17883 | 18778 |
| Remake | 7161 | 7236 | 7711 | 7933 | 17867 | 17868 | 18757 |
| First full any% | 7161 | 7236 | 7712 | 7933 | 17868 | 17869 | 18757 |

The human theory movie uses its last active input on
row 17,862 and reaches the displayed axe **15 frames
after R000**. Its five 8-4 rooms take 696, 440, 369, 873
and 282 frames, respectively. R000 takes 694, 437, 365,
870 and 279. The remake ties all playable stages and
elapsed 8-4 room timings. The first full any% loses one
frame in the first 8-4 room and carries it to the axe.
All three tie R000's eight main playable stage starts.

### Remake against E122

The remake independently ties E122's source and World 8
latches. Both land on the right pipe at X937.75/Y128
and raw speed −24 on 7659. The remake uses a different
horizontal force and starts its last jump on 7689, one
update later than E122. Across 7708–7711 it is 1/8 pixel
farther east at the same raw speed −40 and camera X770.
On 7710 the remake is X815.3125/Y126 and E122 is
X815.1875/Y125. Both first press Down in that window on
7711 and correctly select destination 48/0. The deadline
mouth ends at X812.9375. Neither route offers an earlier
Down-only latch from the measured approach.

The remake reaches X563.5/Y84 on 6843 with raw speed 40,
camera X431 and 132 pixels of integer separation. This is
1/4 pixel ahead of E200 and E204's prior projected clip
recovery. It retains capped motion through 7151 and loses
only 1/16 pixel by 7152, reaching X1335.9375/Y128 at raw
speed 39 and camera X1203. Holding cap through that update
would put it at X1336, still 5/8 pixel short of E210's
X1336.625 prerequisite. Its actual 7160 movement advances
the camera by one pixel and its correct latch is 7161.
The different early clip movement provides a setup for
separate comparison.

[Timing evidence](evidence.json) · [Remake and E122 checkpoints](remake-e122.json)

```sh
python3 experiments/E236-dj-public-warps-comparison/compare.py report all \
  | diff -u experiments/E236-dj-public-warps-comparison/evidence.json -
python3 experiments/E236-dj-public-warps-comparison/compare_e122.py \
  | diff -u experiments/E236-dj-public-warps-comparison/remake-e122.json -
```
