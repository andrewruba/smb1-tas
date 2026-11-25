# E### — Problem title

Replace every `TODO` and fill `experiment.json` before starting. Dates use ISO format; baseline IDs refer to a record bundle.

## Hypothesis and objective

- Baseline record: TODO
- Hypothesis: TODO — explain the mechanism and any delayed setup/payoff.
- Success criterion: TODO — name the intended destination and timing event.
- Frame-rule target: TODO — measured distance to an earlier boundary, or explicitly unknown.

## Reproduction and search bounds

`search.json` contains a harness demonstration. Replace its frame window and
trials with this experiment's hypothesis before searching; see
[the harness guide](../../docs/HARNESS.md).

- Starting state: TODO — reproducible movie prefix/frame and full-state checksum if applicable.
- Emulator/core/settings and ROM checksum: TODO
- Search code/configuration commit: TODO
- Input window, allowed actions, parameters/seeds, budget, and evaluation horizon: TODO
- Exact commands: TODO

Keep large generated output under `local/experiments/E###/`; document which files are local-only. Store selected candidate FM2 files in `candidates/` when useful.

## Results and conclusion

See `results.csv`. Separate local savings, next-section savings, and verified full-run savings. Positive numbers mean faster than the stated baseline; empty cells mean unmeasured.

- Tested scope: TODO
- Findings, including useful failures: TODO
- Interpretation and uncertainty: TODO
- Next action or reason for stopping: TODO
- Promoted record IDs, if any: TODO

Update `experiment.json` and run `python3 scripts/update_progress.py` after meaningful findings. A bounded negative result is not proof of impossibility.
