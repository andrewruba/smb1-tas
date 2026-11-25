# E003 — Optimize the 8-4 raised-pipe walljump

## Hypothesis and objective

Baseline: [R000](../../records/R000-happylee-baseline/README.md). A different
approach brake, walljump, or Left+Right acceleration timing might put Mario
on the raised pipe and into the next room earlier. The baseline stops at the
wall after row 16,163, jumps at 16,164, and enters the pipe at 16,184.
This is a distinct setup from [E002's turn-back wrong warp](../E002-8-4-turnaround/README.md).

Score the **next room's control-ready state**, observed in E001's baseline
FCEUX trace after frame **16,354**; the next ordinary input is 16,355.
The target requires world 7, level 3, mode 1/task 3, engine 8, castle area type
3, AreaPointer 101, EntrancePage 12, and Mario X page 12. Destination fields
alone are insufficient because they load while Mario is still in the source
room. The distance to any earlier pipe-transition gate is not yet established;
measure the actual arrival rather than applying a modulo-21 formula.

## Reproduction and search bounds

Use the unchanged [harness](../../docs/HARNESS.md) and pinned nesl/QuickNES,
ROM, and R000 reference in [setup](../../docs/SETUP.md). `generate.py` enforces
the baseline movie SHA-256. Original reset and controller 2 inputs are retained;
simultaneous directions remain allowed. No random search or insertion/deletion.

- Branch after **16,130** rows; horizon **16,400**.
- Edit controller 1 only within **16,153–16,192**.
- Move the one-frame Left brake from 16,157 to **16,153–16,160**, preserving
  the approach A input through 16,159.
- Start the walljump at **16,161–16,168**, hold A for **1 or 2** frames,
  then hold Right until the LR segment.
- Start seven frames of Left+Right at **16,172–16,178**, then two neutral
  frames and a single Down input. Pipe input moves with this segment; it is
  not widened independently.
- **896 grid combinations plus a no-op = 897 explicit trial entries.**
  The baseline grid tuple is brake 16,157 / jump 16,164 / hold 2 / LR 16,175;
  generation asserts that it exactly reconstructs the original masks.
- Everything outside those edits remains unchanged. Keep later-input timing
  alignment in mind before evaluating or promoting a sectional gain.

Commit this definition before running. From the repository root, using new paths:

```sh
python3 experiments/E003-8-4-walljump/generate.py \
  --out local/experiments/E003/search-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E003/search-001.json \
  --out local/experiments/E003/run-001
```

Large generated configs, trial movies, and traces remain under ignored
`local/experiments/E003/`. Retain compact observations and selected candidates
here. Earlier room readiness is sectional evidence, not a full-run record;
use pinned FCEUX from the original start for selected candidate validation.

## Results and conclusion

Planned; no trials yet. Record measured results and bounded conclusions here.
