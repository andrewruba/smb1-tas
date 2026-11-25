# E002 — Improve the 8-4 turn-back wrong warp

**Result: no gain within the tested bounds.** Baseline:
[R000](../../records/R000-happylee-baseline/README.md). Two completed batches
evaluated **842 trial entries, including controls**; no changed input sequence
reached the intended underwater control-ready state earlier than the baseline.
No record was promoted.

## Hypothesis and objective

Earlier braking, a different Left+Right pulse, or a slightly different jump
start might reverse Mario sooner while still scrolling far enough to load the
underwater destination. The payoff is arrival in the correct underwater
section after its entry animation, not an earlier turn or smaller peak X.
The baseline's prior improvement involved this turn; see the
[trick reference](../../docs/WR_TRICKS.md).

The first batch widened the Down-input window to permit earlier pipe entry.
Because that change itself delayed the original turn, a paired second batch
kept all original pipe inputs. Both used the existing
[bounded input harness](../../docs/HARNESS.md), unrestricted simultaneous
directions, and the same downstream target.

## Search bounds

- Unmodified R000 reference FM2; its SHA-256 is enforced by `generate.py`.
- Replay its original start in pinned nesl/QuickNES. Branch after **16,460 input
  rows**, before the last approach jump; evaluate through row **16,800**.
  Numbers here are 1-based FM2 rows.
- Rebuild controller 1 during **16,483–16,520**: neutral until Left braking,
  then Left except a one-frame Left+Right pulse and five Left+A frames.
- Braking start: **16,485–16,496**. LR pulse: **16,498–16,505**. Jump start:
  **16,500–16,506**. Require pulse before jump: **420 combinations** per arm,
  plus a no-op. There is no random seed, adaptive search, or frame insertion.
- **Wide Down:** overlay Down on the original masks during **16,540–16,560**,
  preserving their other buttons. **Original Down:** preserve those rows
  unchanged. Other movie rows and controller 2 remain unchanged in both arms.
- Target: world 7, level 3, mode 1/task 3, water area type 0, engine routine 8,
  AreaPointer `$0750=2`, EntrancePage `$0751=0`. [E001](../E001-timing-calibration/README.md)
  measured this post-frame state at **16,719**; normal player control resumes
  on the following frame.

## Observed results

Each CSV also contains the harness's separate baseline row. The counts below
cover the **421 explicit trials per arm**, so the two arms total 842 entries,
not 842 distinct movies or 842 independent improvements.

| Arm | Reached target by 16,800 | Did not reach target by 16,800 | Earlier than baseline | Batch wall time |
| --- | ---: | ---: | ---: | ---: |
| Wide Down | 4 | 417 | 0 | 5.79 s |
| Original Down | 2 | 419 | 0 | 5.77 s |

Wide-Down arrivals:

| Trial | Target row | Difference from baseline |
| --- | ---: | --- |
| `noop` | 16,719 | Equal; unchanged movie |
| `b16491-p16502-j16503` | 16,720 | 1 frame later |
| `b16494-p16502-j16503` | 16,722 | 3 frames later |
| `b16495-p16502-j16503` | 16,722 | 3 frames later |

`b16491-p16502-j16503` uses the baseline's original braking/jump timing. In the
wide arm it is the **Down-window-only control**. In the original-Down arm,
that trial and `noop` both reproduce the baseline movie byte for byte and
reach the target at 16,719. No other original-Down grid case reached the target
within this horizon.

The retained [Down-window control movie](candidates/down-window-control.fm2)
is a diagnostic derived from HappyLee's R000 input sequence, **not an
improvement**. A full FCEUX replay confirmed readiness at **16,720** and did
not reach axe completion or the final ending by frame **22,000** with its
unchanged later inputs. The one-frame delay puts the original row-16,720
swim-setup input into the entry-animation transition instead of normal player
control. This explains why a small local timing change cannot safely be
combined with an unchanged downstream movie. See [validation.json](validation.json) and the
[control-handoff trace rows](validation-checkpoints.csv).

## Reproduce and inspect

Use unused config and output paths for each rerun:

```sh
python3 experiments/E002-8-4-turnaround/generate.py \
  --down-window wide --out local/experiments/E002/repro-wide-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E002/repro-wide-001.json \
  --out local/experiments/E002/repro-wide-001

python3 experiments/E002-8-4-turnaround/generate.py \
  --down-window original --out local/experiments/E002/repro-original-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E002/repro-original-001.json \
  --out local/experiments/E002/repro-original-001
```

- [screening-wide.csv](screening-wide.csv) and [screening-original.csv](screening-original.csv)
  preserve the compact per-trial observations.
- [wide-run.json](wide-run.json) and [original-run.json](original-run.json)
  identify the completed runs, clean source commits, and input/tool hashes.
  The source commits were `cc10156` and `15c9fcd`, respectively.
- [results.csv](results.csv) summarizes the findings; [validation.json](validation.json)
  records the selected diagnostic candidate's FCEUX result. Reproduce it with:

```sh
python3 scripts/measure_timing.py \
  --movie experiments/E002-8-4-turnaround/candidates/down-window-control.fm2 \
  --out local/experiments/E002/repro-fceux-001 --limit 22000
```

- Large traces, generated configurations, and the full candidate batches remain
  in ignored `local/experiments/E002/`.

## Conclusion and limits

The original turn was the only successful turn timing in the original-Down
grid at this horizon. Broadening Down did not help it and cost one frame of
underwater readiness. Retain the original inputs as the benchmark.

“Did not reach target by 16,800” does not establish death, impossibility, or
failure at every later horizon. This search fixed most of the preceding route,
jump duration, and later return hop. A future experiment could test a different
setup or coordinate the return hop and subsequent swim inputs; it should not
repeat this grid without a new reason. Any promising sectional gain still
requires later-input alignment and full FCEUX timing verification before
promotion.
