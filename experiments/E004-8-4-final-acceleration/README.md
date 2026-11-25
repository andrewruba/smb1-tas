# E004 — Optimize the 8-4 final-room fast acceleration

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

Commit the definition before trials. Run from the repository root with unused paths:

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

Planned; no trials yet. Record measured outcomes and limitations here.
