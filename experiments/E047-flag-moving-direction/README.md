# E047 — Moving direction through the flag ending

Status: defined, not run. Five explicit Right-only input overlays measure a
source-predicted1.125px castle-walk improvement and the early base landing that
prevents combining it directly with a small earlier acceleration gain. Neither
is presented as a predicted timing win. See the immutable [plan](plan.md).

The branch is1077, horizon2600, with6 logical episodes including the automatic
baseline,1 replay control and11,738 total updates. Complete movies, contact
milestones,540 trace snapshots and independent1-2 reference2486 use the existing
V2 runner. No child continuation is defined.

Check without gameplay:

```sh
python3 experiments/E047-flag-moving-direction/check_definition.py
python3 scripts/try_inputs_v2.py --config experiments/E047-flag-moving-direction/config.json --check
```

After review, commit and GO:

```sh
python3 scripts/try_inputs_v2.py --config experiments/E047-flag-moving-direction/config.json --out local/experiments/E047/pilot-001
```

Immutable plan/config/input manifest, checker, source evidence and runtime are
pinned in `definition.json`. This README and experiment metadata remain mutable
outcome documents outside the pins. Raw logs and RAM stay under ignored local/.
