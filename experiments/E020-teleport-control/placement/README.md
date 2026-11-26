# E020 — Durable placement at the entrance vine

**The smaller teleport survives.** At the 4-2 warp-area entrance vine, Left+Right
changes Mario from X57 to X202 in one input frame, with player page 0 and camera 0
unchanged. The next frame does not snap him back. He falls to floor Y176 at 7914
and remains X202 through 8250 under the selected neutral continuation.
Root's original-start pinned FCEUX replay independently verifies this result.

## Why this placement survives

The vine is at X64, column 4/page 0. Its collision-buffer pointer is $0504,
so PutPlayerOnVine's page-rewrite branch is skipped. Facing 0 still reads $8a
(138) as the low-X adder, producing 64 + 138 = 202. That coordinate is inside the
camera 0 viewport's permitted horizontal range. The screen clamp is still active;
the altered coordinate simply does not violate it.

The 145-pixel after-frame displacement includes normal vine-side movement:
ClimbingSub first moves X57 to 71, then the invalid placement changes 71 to 202.
The matched ordinary-Right control moves only 57 to 71 and stays attached.
Thus the abnormal placement is 131 pixels beyond that ordinary side switch.
FCEUX instruction snapshots at 7895 record facing 0, pointer $0504, X71 on entry
to placement and X202 on exit. This is controller input, with no game-memory
writes by the observer.

## Defined families and observed bounds

The [root plan](../README.md) defined both families before their trials.

| Family | Parent | Branch / end | Explicit entries | Controls |
| --- | --- | --- | ---: | --- |
| Arrival | E019 facing3-high | 7885 / 8080 | 6 | Inherited noop; neutral; Left for 8/16/32/48 frames then neutral |
| Height | Arrival left-8 | 7894 / 8250 | 35 | Inherited noop; Up for 0..128 frames, step 8, then LR or Right, then neutral |

Arrival was run after plan commit 8e80670; height after 9308c1f. The selected
8-frame Left approach attaches at 7890 and reaches a stable left-side setup by 7894:
X57,Y154,facing 1,state 3,ClimbSideTimer 0,camera 0. The exact parent movie hashes,
configurations, tool hashes and source state are retained in the evidence.

Only the first three of 17 LR timings produce X202:

| Up hold before LR | Placement frame | Placement Y | Floor landing at X202,Y176 |
| ---: | ---: | ---: | ---: |
| 0 | 7895 | 154 | 7914 |
| 8 | 7903 | 147 | 7924 |
| 16 | 7911 | 140 | 7934 |

All three keep player page 0, X202 and camera 0 from placement through 8250.
The 17 ordinary-Right controls do not produce this relocation. In the zero-Up
control, Mario stays at X71/Y154, attached, through 8250.

Holding Up longer does not preserve the same setup indefinitely. In the
24-frame Up case, Mario reaches Y136 still attached at 7914, then loses attachment at
Y135 on 7915. Its later LR pulse at 7919 occurs while falling, so it does not invoke
the vine placement. The higher side probe has passed the top climb tile.
Longer holds can lose and reacquire attachment and reset the side-switch timer;
none of the tested 24..128-frame LR timings produces X202. This closes those
specific timings, not every possible higher contact or reattachment sequence.

## What this establishes

This is a durable in-screen relocation and a live continuation on the floor.
This placement arm alone does not establish a landing on top of the first
platform, a level ending, or a downstream/full-run time gain. The first platform
is near X192; all three retained height-family placements land on the floor at
Y176. The subsequent [continuation arm](../continuation/README.md) independently
verifies a 42-frame local gain to correct 8-1, with ordinary obstacle traversal.

The 41 explicit entries include two inherited noops; two automatic direct
baselines and two restoration repeats are additional controls. All restoration
and inherited-noop terminal RAM comparisons pass. Identical ending states do
not imply identical full emulator states or count as duplicate input movies.

## Artifacts and independent verification

- [Screening](evidence/screening.csv): all 41 explicit entries plus two direct baselines.
- [Checkpoints](evidence/checkpoints.csv): attachment, durable placement, floor
  landing, normal side switch and higher-contact loss.
- [Summary](evidence/summary.json): complete native manifests/configurations,
  movie hashes and reference to the existing FCEUX validation.
- Selected full movies: [durable 145-pixel placement](candidates/durable-145.fm2),
  [higher placement](candidates/higher-placement.fm2),
  [normal switch](candidates/normal-switch.fm2), and
  [8-frame Left approach](candidates/approach-left-8.fm2).

The original independent FCEUX evidence remains unmodified under
`local/experiments/E020/fceux-durable-001/`; root coordinates its retained
verification catalog. The summarizer checks its hashes and matches overlapping
player/camera/state fields to the native durable movie through 8250. It does not
launch or substitute for that replay. The other selected movies are native
observations unless separately verified by root.

`summarize.py` checks the retained catalog by default. `--write` creates it
once and refuses existing outputs. Full trace/movie dumps remain ignored under
`local/experiments/E020/arrival-001/` and `height-001/`; no new trials, shared-tool
changes or FCEUX runs were performed while building this catalog.
