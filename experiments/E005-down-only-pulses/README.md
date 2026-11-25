# E005 — Independent Down-only pipe-entry pulses

**Result: no gain within the tested bounds.** Two matched batches evaluated
886 entries covering 616 distinct movies. No Down-only pulse beat the baseline
or arrived earlier than its matching overlay. No record was promoted.

## Hypothesis and objective

Baseline: [R000](../../records/R000-happylee-baseline/README.md). The verified
[game code](../../docs/GAME_CODE.md) clears effective horizontal and vertical
inputs when Down plus a horizontal direction is held while grounded. A dedicated
Down-only pulse might enter the 8-4 turn-back pipe earlier than a Down overlay,
without tying its timing to the previous steering sequence.

The objective is the **correct underwater control-ready state**, baseline
**16,719**, with normal control on the next input frame. Use the E001 calibrated
world 7 / level 3 / mode 1 / task 3 / engine 8 / water area type 0 / AreaPointer
2 / EntrancePage 0 predicate. Earlier Down or pipe contact alone is not a save.
We measure actual arrival; distance to any earlier transition gate is unknown.

This revisits E002 with a concrete source-code reason. Its broad overlay
preserved movement inputs, while E003 tied Down to the end of LR. Neither
isolated independently timed Down-only windows on this original approach.

## Search definition

- Original R000 FM2 and pinned nesl/QuickNES/ROM from [setup](../../docs/SETUP.md).
  `generate.py` enforces the reference movie hash. Shared harness remains unchanged.
- Branch after **16,530**, before the last approach hop; evaluate through **16,800**.
  Original steering and A/B inputs outside the tested pulse remain unchanged.
- Start **16,540–16,560**, length **1–21** frames: **441 pulse combinations**.
  This starts after the original return-hop A hold ends at 16,539.
- First remove the original Down at **16,549**, then insert the selected pulse.
  The last possible edited frame is 16,580. No frame insertion/deletion.
- **Down-only:** the complete pad mask is `..D.....` during the pulse.
- **Overlay:** add Down to the original mask during the same pulse window.
- Each arm adds a `noop` control and `no-down` control (remove 16,549 without
  inserting another pulse): **443 entries per arm, 886 total**.
- Start 16,549 / length 1 exactly reproduces R000. Overlay 16,540 / length 21
  exactly reproduces E002's retained wide-Down control; both byte identities passed.
- Controller 2 and reset remain unchanged. Simultaneous directions are allowed;
  this experiment varies masks intentionally rather than restricting the category.

Down-only also removes B at 16,548. A difference is not by itself proof of
filtering causality. Valid entry additionally requires foot-tile alignment;
the existing timing trace does not log grounded state or routine-local foot samples.

Definition, both searches, and the new FCEUX checks used clean commit `62bcd9e`.
Use new output/config paths when rerunning:

```sh
python3 experiments/E005-down-only-pulses/generate.py \
  --arm down-only --out local/experiments/E005/down-only-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E005/down-only-001.json \
  --out local/experiments/E005/down-only-001
python3 experiments/E005-down-only-pulses/generate.py \
  --arm overlay --out local/experiments/E005/overlay-001.json
python3 scripts/try_inputs.py \
  --config local/experiments/E005/overlay-001.json \
  --out local/experiments/E005/overlay-001
```

## Observed results

Counts below cover explicit entries; each CSV also contains the harness baseline.
There are **442 distinct movies per arm, 616 across both arms**. The batches
therefore contain repeated controls and shared inputs, not 886 unique strategies.

| Underwater-ready frame | Down-only | Overlay | Difference from baseline |
| --- | ---: | ---: | --- |
| 16,719 | 22 | 22 | Equal |
| 16,720 | 145 | 156 | 1 frame later |
| 16,721 | 31 | 21 | 2 frames later |
| 16,722 | 21 | 21 | 3 frames later |
| Not reached by 16,800 | 224 | 223 | Unmeasured |

Down-only took **4.89 s** and overlay **4.92 s**. The 22 ties in each arm are
`noop` and pulses starting at **16,549** with lengths 1–21. Their RAM hashes at
16,800 match baseline. Longer pulses only extend Down after the original entry;
they do not establish a faster or better setup. The no-Down control misses the target.

Only **11 matched windows** differ in arrival: start 16,540, lengths 11–21.
Down-only length 11 misses the horizon while overlay arrives at 16,720. At lengths
12–21, Down-only arrives at 16,721 versus overlay at 16,720. No matched window
shows an earlier Down-only arrival.

[Down-only screening](screening-down-only.csv), [overlay screening](screening-overlay.csv),
and [paired results](paired-results.csv) retain the compact observations. Positions
and RAM hashes are measured at **16,800**, not at the arrival event. The
[Down-only](down-only-run.json) and [overlay](overlay-run.json) manifests preserve
source, timings, counts, and hashes; [results.csv](results.csv) summarizes selected cases.

## FCEUX validation and interpretation

Selected movies derive from HappyLee's R000 inputs. New checks replayed from the
original start; the wide overlay reuses explicitly identified, byte-matched E002 evidence.

| Case | Pipe entry | Underwater ready | Displayed finish / completion |
| --- | ---: | ---: | --- |
| R000 baseline | 16,549 | 16,719 | 17,868 / ending 18,757 |
| [Two-frame Down tie](candidates/two-frame-down-tie.fm2) | 16,549 | 16,719 | 17,868 / ending 18,757 |
| [Wide Down-only](candidates/wide-down-only.fm2), 16,540–16,560 | 16,551 | 16,721 | No axe or ending by 22,000 |
| Wide overlay, same window | 16,550 | 16,720 | No axe or ending by 22,000; reused E002 replay |

The two-frame tie differs from baseline only by holding Down on row **16,550**,
after pipe entry. Its logged trace differs only in that frame's saved controller
byte. The displayed finish was checked in the captured images; see
[tie validation](validation-tie.json) and [frame 17,868](evidence/frame-17868.png).
Matching logged fields and RAM snapshots are not proof of complete emulator-state identity.

Wide Down-only removes the original Left steering at 16,540–16,542. At 16,540,
its raw X speed is **220 (signed −36)** versus baseline **218 (−38)**; the baseline
reaches **216 (−40)** on the next frame. The pulse interrupts acceleration before
entry, and the measured arrival is two frames later. This demonstrates that sending
Down earlier is not a free intervention; it does not establish that the grounded
input filter caused either broad pulse's delay. See [wide Down-only validation](validation-wide-down-only.json)
and [trace checkpoints](validation-checkpoints.csv).

The matching overlay is byte-identical to
[E002's retained control](../E002-8-4-turnaround/candidates/down-window-control.fm2).
Its existing 22,000-frame validation is reused rather than counted as a new replay;
[reused-evidence metadata](validation-reused-overlay.json) records the match and source.
Both delayed movies retain the original later inputs, so their failed continuation
is bounded evidence, not proof that a retimed continuation is impossible.

```sh
python3 scripts/measure_timing.py \
  --movie experiments/E005-down-only-pulses/candidates/two-frame-down-tie.fm2 \
  --out local/experiments/E005/repro-tie-001 --limit 19000
python3 scripts/measure_timing.py \
  --movie experiments/E005-down-only-pulses/candidates/wide-down-only.fm2 \
  --out local/experiments/E005/repro-wide-001 --limit 22000
```

## Conclusion and limits

Keep the original single Down at 16,549. This grid found no saving and no useful
earlier-arrival state. It fixes the approach and return-hop setup; different
steering, collision alignment, or earlier destination loading remain untested.
Do not repeat these pulse windows on the same approach without a new reason.
Bulk evidence stays under ignored `local/experiments/E005/`. The shared harness
and timing tools are unchanged; no record or graph point was added.
