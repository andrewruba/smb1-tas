# E001 — Calibrate the baseline finish measurement

**Status:** active. **Baseline:** [R000](../../records/R000-happylee-baseline/README.md).
This is measurement work; no improved TAS is claimed. See the measured event
conventions in [TIMING.md](../../docs/TIMING.md); repeat and tail controls are in progress.

## Question and success criterion

Which precisely defined event and frame-count convention reproduce the published
baseline's timing and distinguish a real one-frame improvement from trimming
input or changing post-finish playback?

Success means a documented, reproducible measurement in the pinned FCEUX setup,
with the relationship between input rows, emulator frames, finish event, and
published timing explicitly reconciled. Preserve the distinction between TAS
timing and RTA timing. Do not choose an arbitrary offset merely to match 17,868.

## Starting state and scope

- Replay the unchanged reference FM2 with its original power-on/reset sequence,
  matching ROM checksum, NTSC timing, and original PPU settings.
- Record the source/toolchain commit and baseline movie checksum before measuring.
- Inspect the final 8-4 sequence and relevant timing rules. Use earlier level
  transitions to establish comparable next-playable-section events for searches.
- The existing FCEUX and nesl checks reached the ending screen. Their late
  checkpoint at roughly 18,757 frames establishes completion, not the TAS score.

## Planned work

1. State the finish convention from the publication/rules and inspect the baseline
   around the final required inputs and gameplay completion.
2. Log frame counters and the relevant game-state transitions without modifying
   RAM; reconcile any reset, zero/one-based indexing, and input-end differences.
3. Repeat from the original start to demonstrate determinism. Use controlled
   input/ending-length variations to check that irrelevant trailing changes do not
   masquerade as earlier completion.
4. Save exact commands, measurements, settings, and the calibration report here.
   Update this experiment's status and regenerate the progress index.

## Results and limitations

The first FCEUX trace observed the internal axe event at 17,867 and the
published sprite-disappearance endpoint at 17,868. Repetition and neutral-tail
controls remain to be recorded in `results.csv`. Put large traces and video under
`local/experiments/E001/`; commit the compact evidence and eventual report.

Read [frame rules](../../docs/FRAME_RULES.md) and the
[experiment workflow](../../docs/WORKFLOW.md) before continuing.
