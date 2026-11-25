# E006 — Baseline movement profile and setup hypotheses

## Objective and bounds

Use R000's already recorded E001 FCEUX baseline trace, through the calibrated
17,868-frame displayed endpoint. Profile position, speed, reversals, camera offset,
and scripted transitions, then inspect the verified game code to form hypotheses
that change earlier setup. This is an analysis task, not an input search or record attempt.

Group contiguous after-frame samples with mode 1 / task 3 / engine 8 by world,
level, and area type. Each group is a control segment; destination-pointer changes
alone must not split it because they happen during ordinary movement. This flag
is an after-frame proxy, not a claim that every sampled frame ran player control.
Exclude segment boundaries and large coordinate discontinuities from movement
statistics. Distinguish zero velocity from unchanged position: collision ejection
can move Mario despite a zero stored speed. Treat pixel dwell as a hotspot metric,
not recoverable frames. Include transitions and frame-rule effects in hypotheses.

`profile.py` will generate complete per-pixel occupancy and compact summaries in
an ignored local output directory. Keep useful summaries and source provenance
here. Hypotheses need measured starting windows, source conditions, state metrics,
long-term payoff, and a falsification test. No emulator or shared harness changes.

## Reproduce

```sh
python3 experiments/E006-baseline-profile/profile.py \
  --out local/experiments/E006/profile-001
```

The source trace is local-only under E001; reproduce it with the pinned timing
tool if absent, and supply its matching measurement metadata. See [timing](../../docs/TIMING.md).

## Results

Analysis planned. No improvement claim.
