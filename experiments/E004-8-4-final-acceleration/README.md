# E004 — Optimize the 8-4 final-room fast acceleration

**Result: no gain in the tested grid.** None of the 810 combinations improved
early position or axe arrival. One changed movie tied the full baseline.

## Hypothesis and objective

Baseline: [R000](../../records/R000-happylee-baseline/README.md). After the last
pipe, Mario uses a backward-facing short hop and a landing boost to accelerate.
The baseline becomes controllable after **17,589**, starts with LR at 17,590,
hops at 17,591, lands at 17,611, applies RB at 17,612 and Left at 17,613, and
first reaches maximum X speed 40 after **17,621**. A different first input,
hop, or boost timing might leave him farther ahead and reach the axe earlier.
See the [fast-acceleration trick reference](../../docs/WR_TRICKS.md).

Primary metric: first final-world victory mode/task-0 match, the calibrated
internal axe event at **17,867**. The comparable displayed endpoint is **17,868**;
confirm it in FCEUX before claiming a record. This final-room objective can save
individual frames without another ordinary level-ending frame rule.

Secondary metric: world X position and speed at **17,624**, before the next
scripted jump. Run every trial at both horizons, so an early acceleration gain
is retained even if later, unchanged jump inputs fail. A pixel gain is not a
frame saving or a verified beneficial continuation state.

## Reproduction and search bounds

Use pinned nesl/QuickNES and the original ROM/movie from [setup](../../docs/SETUP.md),
with the [existing harness](../../docs/HARNESS.md) unchanged. `generate.py` checks
R000's movie hash. Branch after **17,589** rows; edit controller 1 only during
**17,590–17,622**. Preserve controller 2, reset, and the rest of the input movie.
Simultaneous directions are allowed. There is no random search or frame insertion.

- Start with Right throughout the editable window.
- First-frame mask at 17,590: **neutral, L, R, LR, RB, or LRB**.
- Hop start **17,590–17,594**, holding A for **1–3 frames** over those masks.
- Boost frame **17,608–17,616**: neutral at boost−1, RB at boost, L at boost+1,
  then Right. No later hop retiming in this initial grid.
- **810 combinations plus a no-op = 811 explicit trial entries per horizon**.
  The two horizons repeat the same inputs; they are not separate strategies.
- Baseline tuple: initial LR / hop 17,591 / hold 1 / boost 17,612. Generation
  asserts identical masks; verify the exported movie is byte-identical to R000.
- Startup horizon **17,624**, no target: compare world X as
  `(x_page * 256 + x_pixel) * 256 + x_subpixel` in 1/256-pixel units.
- Axe horizon **17,950**, target world `$075F=7`, level `$075C=3`, mode `$0770=2`,
  task `$0772=0`. All later inputs remain at their original rows.

Definition, both searches, and FCEUX validations used clean source commit
`bc71ea7`. Run from the repository root with unused config/output paths:

```sh
python3 experiments/E004-8-4-final-acceleration/generate.py \
  --metric startup --out local/experiments/E004/startup-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E004/startup-001.json \
  --out local/experiments/E004/startup-001
python3 experiments/E004-8-4-final-acceleration/generate.py \
  --metric axe --out local/experiments/E004/axe-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E004/axe-001.json \
  --out local/experiments/E004/axe-001
```

Keep bulk traces and candidate batches under ignored `local/experiments/E004/`;
retain compact results and selected movies here. If a local gain fails the fixed
continuation, inspect it before rejecting the acceleration mechanism. Whole-run
improvements require original-start FCEUX completion and visual timing validation.

## Results and conclusion

Each batch evaluated **811 explicit entries**, plus the harness's separate
baseline row. The two batches are **1,622 trial evaluations of the same 811
entries**, not 1,622 unique strategies. They export 810 distinct movies: two
entries reproduce R000 byte for byte, and 809 movies change inputs.

| Measurement | Tied baseline | Worse / missing by horizon | Better |
| --- | ---: | ---: | ---: |
| Position after 17,624 | 3 | 808 behind | 0 |
| Axe by 17,950 | 3 at 17,867 | 808 missing | 0 |

Startup evaluation took **2.92 s**; axe evaluation took **11.92 s**. The three
ties are `noop`, `lr-j17591-h1-b17612` (original inputs), and
`lrb-j17591-h1-b17612` (adds B to row 17,590). Only those entries have raw X
speed **40** at 17,624. The closest non-ties are **8.125 pixels behind**, at
speed 24. No early position gain was lost solely to the fixed later jumps.

[screening.csv](screening.csv) joins both horizons by trial ID, preserving
position, speed, RAM hashes, and axe observations. `startup_lead_256px` measures
1/256-pixel units; it is **not frames saved**. Startup columns are observed at
17,624, and the final RAM hash at 17,950. The two compact run manifests,
[startup](startup-run.json) and [axe](axe-run.json), identify hashes, counts,
source, and local output. [results.csv](results.csv) summarizes selected cases
and separates unmeasured timing from zero saving.

## FCEUX checks and what they show

Both selected movies are derived from HappyLee's R000 input sequence and were
replayed from the original start with the unchanged pinned FCEUX measurement tool.

| Selected case | X lead at 17,624 | Raw X speed | Displayed finish | Ending |
| --- | ---: | ---: | ---: | ---: |
| [Extra initial B](candidates/initial-b-tie.fm2) | 0 pixels | 40 | 17,868 | 18,757 |
| [Boost one frame early](candidates/one-frame-early-boost.fm2) | −8.1875 pixels | 24 | Not reached by 19,000 | Not reached by 19,000 |

The extra-B movie changes only row **17,590**. Its logged FCEUX trace differs
from baseline only in the saved controller byte on that frame; the two headless
RAM snapshots also match baseline. The axe trigger is **17,867**, and the
visually checked endpoint is **17,868**. The three finish PNGs match E001's
baseline byte for byte. See [tie validation](validation-tie.json) and
[frame 17,868](evidence/frame-17868.png). This is an equal-time diagnostic,
not a record or proof of complete emulator-state identity.

The early-boost diagnostic moves the neutral/RB/L sequence one frame earlier.
It applies RB on the landing frame **17,611**, then L at 17,612. The trace
shows speed 24 at 17,611, 23 at 17,612, and 24 at 17,613; it never achieves the
baseline's speed 40 during the measured startup window. By 17,624 it trails
by 8.1875 pixels. With the original later inputs it misses the remaining route
and never reaches the axe within the 19,000-frame replay. See
[negative validation](validation-early-boost.json) and
[baseline/candidate checkpoints](validation-checkpoints.csv).

```sh
python3 scripts/measure_timing.py \
  --movie experiments/E004-8-4-final-acceleration/candidates/initial-b-tie.fm2 \
  --out local/experiments/E004/repro-tie-001 --limit 19000
python3 scripts/measure_timing.py \
  --movie experiments/E004-8-4-final-acceleration/candidates/one-frame-early-boost.fm2 \
  --out local/experiments/E004/repro-early-boost-001 --limit 19000
```

Bulk evidence remains local-only in `local/experiments/E004/`, including both
search batches and `fceux-tie-001/` / `fceux-early-boost-001/`. Shared harness
and timing scripts were not changed. No record was promoted or graph point added.

## Limits and next direction

Keep the original startup as the benchmark and stop this grid. Its successful
hop and boost timing is narrow, but the result only covers the listed masks and
windows. It does not exclude a different sustained B/direction pattern, a changed
pipe-exit state, another hop shape, or a coordinated later route. The 808 missed
axe targets are failures by the stated horizon with fixed later inputs, not
proof of death or impossibility. A future experiment should use a materially
different setup or another trick instead of repeating these nearby timings.
