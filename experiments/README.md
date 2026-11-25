# Experiments

Create one `E###-short-problem-name/` folder for each bounded research question, using [the experiment template](../templates/experiment/). Keep stable IDs and record both useful negative results and promising partial gains.

Each folder contains:

- `experiment.json`: ID, status, baseline, date, short outcome, and resulting record IDs.
- `README.md`: hypothesis, setup, search bounds, reproducible commands, and findings.
- Search code/configuration as needed, plus `results.csv` for selected measurements.
- Optional `candidates/` containing promising FM2 inputs, not every generated trial.

Large output belongs under ignored `local/experiments/E###/`. Record bundles belong in `records/` only after full-run timing verification.

Follow [WORKFLOW.md](../docs/WORKFLOW.md). The [progress index](../PROGRESS.md) is generated from metadata; update it with `python3 scripts/update_progress.py` after changing an experiment's status or summary.
