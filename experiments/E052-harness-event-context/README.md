# E052 — Bounded event context and failure history

This regression implements the next small testing improvement requested at the
E051 breakpoint. The [fixed plan](PLAN.md) replays existing controller histories;
it does not search new inputs or claim a faster TAS. R000 remains the timing
reference. The [V3 guide](../../docs/HARNESS_V3.md) describes the observer contract.

The defined checks recover E051's missing frame4292 death context, then exercise
E045's saved checkpoints with one failed and one tied continuation. Full bounds,
source hashes and expected comparison counts are fixed before execution.

```sh
python3 experiments/E052-harness-event-context/check_definition_v2.py
python3 scripts/try_inputs_v3.py --config experiments/E052-harness-event-context/failure.json --out local/experiments/E052/failure-002
python3 scripts/try_inputs_v3.py --config experiments/E052-harness-event-context/children.json --out local/experiments/E052/children-001
```

The first preflight failed before emulation on boolean job serialization; the
[correction](PLAN-V2.md) preserves that failure and changes no gameplay inputs.
Corrected regression results are pending. Complete original-start FCEUX timing remains necessary for
any future game improvement; native observer regression is not that verification.
