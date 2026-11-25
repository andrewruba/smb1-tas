# E003 — Optimize the 8-4 raised-pipe walljump

**Result: no gain in 897 trial entries.** One changed movie tied the baseline
through a complete FCEUX replay; no record was promoted.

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

Definition and search source: clean commit `67873a0`. From the repository root,
using new config/output paths for each rerun:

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

**No gain within these bounds.** The batch completed in **9.28 seconds** using
897 explicit entries (896 grid combinations plus a no-op). The harness also
records a separate baseline row. Exports contain 896 distinct movies: the no-op
and original grid tuple both reproduce R000 byte for byte; 895 movies change inputs.

| Next-room control-ready frame | Explicit entries | Difference from baseline |
| --- | ---: | --- |
| 16,354 | 3 | Equal: two baseline controls and one changed movie |
| 16,355 | 2 | 1 frame later |
| 16,356 | 2 | 2 frames later |
| 16,357 | 2 | 3 frames later |
| Not observed by 16,400 | 888 | Unmeasured |

All eight grid cases reaching the target use jump **16,164**, hold **2**, brake
**16,156 or 16,157**, and LR start **16,175–16,178**. None arrives earlier.
[screening.csv](screening.csv) preserves every compact observation;
[run-summary.json](run-summary.json) records counts, source, duration, and hashes.
[results.csv](results.csv) separates sectional observations from full-run timing.
Positions and RAM hashes in the screening table are measured at the **16,400
horizon**, not at the arrival event.

The fastest changed trial, `b16156-j16164-h2-r16175`, moves Left from row 16,157
to **16,156**; these are its only two changed FM2 rows. Its X fraction trails the
baseline by 32/256 pixel after braking. This difference persists into pipe entry
but gives no earlier entry or arrival. The logged FCEUX fields become identical
after frame **16,232**; the headless 2 KiB RAM snapshots also match at 16,400.
These checks do not prove complete emulator-state identity or a future setup benefit.

The retained [earlier-brake movie](candidates/earlier-brake-tie.fm2), derived from
HappyLee's R000 inputs, is an **equal-time diagnostic**, not a new record. Pinned
FCEUX replay from the original start verified:

| Event | Baseline | Changed movie |
| --- | ---: | ---: |
| Raised-pipe next room ready | 16,354 | 16,354 |
| Underwater room ready | 16,719 | 16,719 |
| Internal axe trigger | 17,867 | 17,867 |
| Displayed axe endpoint | **17,868** | **17,868** |
| Late ending completion | 18,757 | 18,757 |

The displayed endpoint was visually checked in the captured frames; the three
PNG files match E001's baseline images byte for byte. See
[validation.json](validation.json), [trace checkpoints](validation-checkpoints.csv),
and [frame 17,868](evidence/frame-17868.png). Reproduce full validation with:

```sh
python3 scripts/measure_timing.py \
  --movie experiments/E003-8-4-walljump/candidates/earlier-brake-tie.fm2 \
  --out local/experiments/E003/repro-fceux-001 --limit 19000
```

The search and FCEUX validation both ran from clean commit `67873a0` with the
existing harness and timing tools unchanged. Bulk evidence is local-only in
`local/experiments/E003/run-001/` and `local/experiments/E003/fceux-tie-001/`.

Stop this grid here and keep R000 as the benchmark. The 888 missing targets are
bounded failures to arrive by 16,400, not proof of impossibility. This experiment
fixes the preceding approach jump, couples Right acceleration to jump release,
uses seven LR frames, and couples Down to LR start + 9. Different contact setups,
independent acceleration/pipe timing, or a longer evaluation horizon remain
untested. No record was promoted; the improvement graph remains unchanged.
