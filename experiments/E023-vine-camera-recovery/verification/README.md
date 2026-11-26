# E023 — Original-start FCEUX verification

Five original-start replays use pinned FCEUX 2.8.0, NTSC/original PPU, and the
verified Japan/USA PRG0 ROM. Movie playback supplies controller inputs, including
opposite directions. Observers read RAM/registers and capture screenshots; they
do not modify game state or load savestates.

| Case | Logged frames | Overlapping native frames | What it verifies |
| --- | --- | ---: | --- |
| late-control, E022 camera-step parent |7508–7640|84|First lift landing, later rejected airborne jump and missed lift |
| lift-to-block |7554–7640|81|Earlier camera step, repaired lift landing/jump, grounded Y112 foothold |
| second-fast |7554–7705|149|Second positive step, ending in falling state |
| second-lift |7554–7750|194|Second positive step and immediate landing on the cycled lift |
| repeat-continuation |7554–8122|566|Same two positive steps and retained bounded continuation |

All **1074 overlapping frames match all 156 common fields**. Frame windows differ
from native branching horizons, so this is not a claim of per-frame comparison
for every original-start input. The original-start FCEUX playbacks themselves
include the complete prefixes. No flag/axe hooks occur in these logged windows;
no complete-run timing or unlogged later suffix is validated.

[Summary and exact commands](evidence/summary.json) retain movie, ROM, emulator,
driver/worker, trace and screenshot hashes. [Checkpoints](evidence/checkpoints.csv)
and [instruction snapshots](evidence/hooks.csv) preserve compact decisive state.
Full logs, traces, screenshots and runtime configurations remain local-only.

At 7513 the late control's platform-land hook sees falling Mario and the descending
lift; after that frame Mario is grounded at Y80 with lift Y112. The fresh A attempt
at 7604 reaches `ProcJumping` in state 2, with no `InitJS` call. At 7618 the platform
test sees Mario's left bounding-box edge 41 and the lift's right edge 35: horizontal
overlap is already lost as Mario reaches the lift's height. In the repaired
route, platform landing occurs 7590, the jump starts 7595, and background grounding
places Mario at Y112 on 7629.

The slower repeated route places Mario at X2954 on 7737 with camera 978 and saved
scroll 1. On 7738 the camera advances to 979, the screen correction returns Mario
there, and later platform collision places him at Y35 on the lift at Y67. Thus the
grounded post-correction state is real, not an inference from a large coordinate.
The faster route's 7693 correction leaves Mario falling instead.

New platform/jump/foot hook addresses were resolved against the byte-identical
generated symbols; their names and addresses are documented in `trace.lua`.
The cached camera and vine hooks retain the E022 observation convention.
Scratch foot tiles are meaningful only at the declared `foot_tiles` instruction.

Reproduce a retained route with a fresh output directory:

```sh
python3 experiments/E023-vine-camera-recovery/verification/trace.py --movie experiments/E023-vine-camera-recovery/candidates/repeat-continuation.fm2 --out local/experiments/E023/fceux-repeat-NEW --start 7554 --end 8122
```

Verify retained evidence against the existing local runs:

```sh
python3 experiments/E023-vine-camera-recovery/verification/summarize.py
```

The one-time `--write` mode refuses an existing evidence directory. Cases and
their native comparisons are declared in `cases.json`; unchanged native movie
observations are not counted as new controller-search entries.
