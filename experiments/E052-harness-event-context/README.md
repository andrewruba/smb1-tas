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

## Verified results

The original preflight failed before emulator launch on boolean job serialization.
The [correction](PLAN-V2.md) preserves that failure and changed no gameplay inputs.
Both corrected historical runs completed under committed definition604e6ad:

| Check | Failure history | Parent/children | Total |
| --- | ---: | ---: | ---: |
| Logical episodes |2|4|6|
| Independent replay controls |1|3|4|
| Emulator updates |11,238|18,626|29,864|
| Replay RAM comparisons |2,419|1,054|3,473|
| Context snapshots |34|125|159|
| Event references |2|10|12|

All five distinct complete movies match their prior retained hashes. All shared
fields and864 stored full-RAM observations match E051/E045, with original event
scores and terminal states unchanged. Twelve windows would contain186 samples
if stored separately; overlap sharing retains159 and every reference. The
synthetic suite also covers final-frame triggers, missed events, inherited
failure history, corrupt outputs and exact execution schedules. All56 tests pass.

The new [failure window](failure-window.csv) fills the E051 diagnostic gap:
frame4290 has a one-pixel vertical gap, frame4291 first shows overlapping boxes
but internal counter219 is odd, and frame4292/counter220 enters death engine11.
Mario is X491/Y173, box[115,193,125,205]; slot2 is Spiny18 atX497/Y184,
box[121,198,131,204]. `PlayerEnemyCollision` skips odd counters; `EnemyStomped`
routes a Spiny contact to injury. The measured state and source support that
explanation. No instruction hook was run, so these are end-of-frame observations,
not a direct trace of the responsible CPU instruction.

The five-slot event at6285 is near X369 after the earlier death; its reference
correctly says `after_first_observed_failure`. It is not the required castle
setup. The E045 failed child still dies16089, and its successful sibling still
reaches the correct room16354, a timing tie. No input was repaired or expanded.

```sh
python3 experiments/E052-harness-event-context/check_results.py
python3 -m unittest discover -s tests
```

[Evidence](evidence.json) pins the completed local outputs; the checker rederives
the counters, archive comparisons, context union and compact CSVs offline.
Bulk full-RAM output remains local-only under the two run directories above.
The reusable improvement is complete. New research should use event context and
an explicit usable checkpoint before varying later release inputs. Failure
history labels do not count lives, infer exact resets or rule out intentional
death routes. R000 remains17,868 displayed frames; this is no timing promotion.
