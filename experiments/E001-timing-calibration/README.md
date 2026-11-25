# E001 — Calibrate the baseline finish measurement

**Completed. Baseline:** [R000](../../records/R000-happylee-baseline/README.md).
The published comparison endpoint is the **first displayed axe-completion frame,
17,868**. The internal axe event occurs at **17,867**. These are different from
the last active input row, 17,849, and the later ending checkpoint, 18,757.
No improved TAS is claimed.

## Question and result

We needed a reproducible finish convention that would distinguish real gameplay
savings from shortening the input file. Pinned FCEUX 2.8.0, NTSC/original PPU,
reproduced the reference's displayed endpoint. CPU execution at `$DE0E` and the
final-world transition to victory mode both occurred at frame 17,867; screenshots
show sprites disappearing one displayed frame later, matching the published
17,868-frame convention. See [the timing guide](../../docs/TIMING.md) for counter
semantics, source references, and the exact underwater predicate.

The following five controls ran from the original start with neutral controllers
after the movie ended. The negative control is an expected failure to complete,
not a failed measurement run.

| Control | Input rows | Internal axe | Displayed endpoint | Underwater ready | Ending | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Baseline A | 17,868 | 17,867 | 17,868 | 16,719 | 18,757 | Passed |
| Baseline B | 17,868 | 17,867 | 17,868 | 16,719 | 18,757 | Passed |
| Remove 19 trailing neutral rows | 17,849 | 17,867 | 17,868 | 16,719 | 18,757 | Same gameplay timing |
| Append 21 neutral rows | 17,889 | 17,867 | 17,868 | 16,719 | 18,757 | Same gameplay timing |
| Truncate before final jump inputs | 17,843 | — | — | 16,719 | — | No axe or ending by frame 19,000 |

All four completing controls have identical **logged trace files**, SHA-256
`246a944d4053bf040c174ee5ddcfb4c272f45ea528cc734aa757b742b1097201`.
Those traces contain selected RAM fields and an OAM count; this does not establish
identity of every RAM byte or the entire emulator state.

## Visual and section checkpoints

| Internal axe frame 17,867 | Published endpoint 17,868 | Following frame 17,869 |
| --- | --- | --- |
| ![Sprites visible at 17867](evidence/frame-17867.png) | ![Sprites disappear at 17868](evidence/frame-17868.png) | ![Sprites return at 17869](evidence/frame-17869.png) |

In the 8-4 underwater room, mode/task become 1/3 at 16,622 while entry animation
still remains. Normal control is ready after 16,719 and consumes the next input
at 16,720. The headless harness baseline and no-op both found the same 16,719 target
and had the same end-RAM hash at horizon 16,800. This validates the baseline use
of that predicate, not frame-by-frame equivalence between emulator cores.

World 1-1 becomes control-ready after frame 196; normal input is first consumed
at 197. The connection `17,868 - 197 = 17,671` agrees with the publication's RTA
frame total, but this work does not independently calibrate every RTA timing rule.

## Reproduce

Run from the repository root with the [pinned local tools](../../docs/SETUP.md).
Choose a new output directory each time. The control command launches five native
FCEUX windows sequentially on this Mac; each closes automatically after roughly
10 seconds. Generated traces, config, control movies, and screenshots stay local.

```sh
python3 experiments/E001-timing-calibration/run_controls.py \
  --out local/experiments/E001/calibration-NEW

python3 scripts/measure_timing.py \
  --movie movies/reference/happylee-smb-warps-1715M.fm2 \
  --out local/experiments/E001/baseline-NEW
```

For a candidate, substitute its full FM2 path in the second command. Inspect
`measurement.json`, `events.csv`, `trace.csv`, and the axe-neighborhood PNGs.
Measurement `status: complete` means the probe ran; require `full_completion: true`
and a valid finish event to establish successful gameplay completion. A missing
finish must remain unmeasured, rather than becoming a zero or a large saving.

## Evidence, provenance, and limits

- [calibration.json](calibration.json): verified scope, all five measurement
  records, exact commands, ROM/emulator/script hashes, and headless check metadata.
- [measurement-summary.csv](measurement-summary.csv): compact control comparison.
- [baseline-checkpoints.csv](baseline-checkpoints.csv): selected trace rows around
  control handoff, axe contact, and the ending.
- [results.csv](results.csv): control outcomes using the experiment result schema.
- Full originals are ignored local files under
  `local/experiments/E001/calibration-001/`; headless output is under
  `local/experiments/E001/underwater-001/`. They are absent from fresh clones.

Measurements ran after plan commit `f8ebd40a377dc1f1ac71802b3ff613ce0cc9468f`
with an uncommitted control-runner script. The recorded worker/driver and control-script
hashes identify that implementation; the commit alone does not. The frozen R000
adoption snapshot remains unchanged.

The calibration covers this ROM/start sequence and pinned FCEUX setup, plus the
specified 8-4 underwater readiness event. Other section predicates need their own
validation. For prospective records, check the displayed endpoint relationship,
replay through successful completion, and compare against the same convention.
