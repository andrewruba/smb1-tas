# E058 — Offline inventory-event report

Defined at the requested testing breakpoint. The [plan](PLAN.md) specifies a
read-only report over six existing trace archives and synthetic unit fixtures.
It targets the false-positive inventory and timer signals exposed by E051–E057.

Baseline: R000, 17,868 displayed frames. No new controller inputs or gameplay are
part of this regression. No timing improvement is claimed.

Status: completed. Six archives provide 5,481 observations across 10 episodes;
396 event records reproduce the expected timer, slot and failure distinctions.
All 102 tests and 2,508 independent slot-field comparisons pass.

```sh
python3 experiments/E058-harness-inventory-report/check.py
python3 -m unittest discover -s tests
```

See [results and limitations](RESULTS.md), the [tool guide](../../docs/INVENTORY_REPORT.md)
and `evidence.json`. The input definition is committed at `37a05f7`, shared tooling
at `592c7b1`, and the pinned regression checker at `dada062`. Full generated reports
remain local-only under `local/experiments/E058/inventory-001/`.
