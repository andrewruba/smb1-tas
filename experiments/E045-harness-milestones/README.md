# E045 — Regress milestone and continuation tooling against E044

## Completed historical regression

The committed definition was executed from clean launch commit
`c5dc4943c5be443428383fce9219683fbbd72cec`. All 36 logical episodes, 32 replay
controls and 40,629 updates completed within the declared bounds. Every full
movie export matched its historical hash: 34 distinct movies, zero new input
histories. [Compact verification evidence](evidence/regression.json) records
the local output hashes, tool hashes and launch provenance.

All 306 historical RAM pairs match: 49 event snapshots, 221 selected trace
samples and 36 terminal states. All 3,400 watched values match those RAM bytes.
The live-state child replay controls additionally compare 10,769 post-checkpoint
or baseline frames, plus each child's checkpoint. These are native regression
checks; no new FCEUX run or displayed-finish validation is implied.

The new tooling retains hold5's useful full-speed landing at 16086 despite its
missing room target. It then evaluates the exact 31 recorded recovery histories.
Five changed children reach the correct room at 16354: each has reference delta
zero and a blank parent delta because hold5 misses. Together with automatic
baseline and root noop, seven episodes reach that same target. Hold5's missed
horizon remains distinct from hold6/7's observed engine11 failure at 16115.

The broad useful-ground predicate matches different positions in the baseline
and changed parent. Its 47-frame first-match delta is a contact diagnostic,
not a route-time gain. The correctly scoped room milestone remains the score.

This completes the defined harness regression, not the active TAS improvement
goal. R000 remains 17,868 displayed frames with zero verified saving. The next
gameplay family must be separately defined before it uses the new runner.

## Frozen definition before execution

This experiment defines a tooling regression using **only existing E044 input
histories**. It does not select a new controller input, search for a new route,
or claim a timing improvement. The following scope was reviewed and committed
before execution; its runtime pins remain immutable.

The baseline is R000, HappyLee's original 17,868-row NTSC warps movie. The
initial fixture consists of E044's four fixed entries from consumed input row
16036 through 16420. The continuation fixture attaches E044's 31 existing
recovery entries to the exact `hold-5` checkpoint after row 16085, through the
same 16420 horizon. No rows are inserted or deleted. Full movie exports must
match the historical E044 hashes, including headers, reset/power commands,
controller 2 and every controller-1 row outside the original edits.

There are 35 explicit fixture entries and 34 distinct complete movies:
recovery/noop duplicates initial/hold-5. Automatic baseline/repeat checks and
checkpoint replays are controls, not new independent input histories.

## Why these fixtures

E044's three initial A-hold extensions create a new slot-0 paratroopa demotion
at 16069. The hold5 history then reaches full-speed ground at 16086, although
its inherited suffix never reaches the intended room by 16420. Thus terminal
success alone would miss its useful intermediate state. The existing recovery
family reaches several pipe-top and early floor states; five histories reach
the correct room at 16354. These observed events test both useful-state
retention and honest downstream scoring.

The hold5 checkpoint at 16085 is X2226.0625, Y172, vertical speed5, state1,
current/cached horizontal speed40, force88, facing2, moving1, collision255,
and previous A/B128. Both vertical forces are144, Y fraction0 and dummy16.
The checkpoint precedes the useful landing and retains a held A bit; the
recovery edits explicitly release A on 16086 before later fresh jumps.
Restoration must use a complete emulator savestate, never a RAM transplant.

## Independent timing reference

The correct-room target is world7, level3, mode1, task3, engine8, castle
area-type3, pointer101, entrance12 and player page12. The reference target
frame is **16354**, measured for R000 in the retained initial E044 observations.
It is not inferred from the recovery parent: hold5 and its recovery no-op do
not reach this target within the horizon.

Expected target observations are fixed before the regression:

- Initial baseline and noop:16354. Initial hold5/6/7: no target by16420.
- Recovery baseline and noop: no target by16420.
- Recovery jump16090 with holds6/8/10/12/16:16354; all other recovery entries:
  no target by16420.

A reached target equal to16354 is a tie, even when a parent misses. Failure to
reach the target has no numeric timing delta. Milestone discoveries remain
diagnostics. This experiment does not promote a record or replay to the
calibrated final axe endpoint.

## Regression evidence and scope

The fixture generator and checker will pin the historical initial/recovery
configs, full movie manifests, retained observation manifests and local full
RAM logs. It must reconstruct every complete FM2 hash before any gameplay.
After authorized execution, each emitted event snapshot must match the
corresponding historical trial/frame RAM, and every target/terminal result
must agree with its existing observation. Checkpoint restore, unchanged parent
continuation, no-op and baseline-repeat controls remain required.

The exact limits are36 logical episodes and40,629 emulated updates:16,036
original-prefix updates,1,920 root updates,31 × (335 child +384 independent
replay) updates, and384 baseline-repeat updates. The32 controls compare10,769
after-checkpoint/baseline samples, plus31 complete checkpoint RAM/counter
comparisons. These are repeated historical inputs, not extra search entries.

The four milestones are a frame16085 engine8 checkpoint, the slot0 ID14→0
demotion with vertical speed252 at16069, the first engine8/state0/raw40 sample
within16086–16133, and the correct-room target. Historical evidence predicts49
milestone rows. The selected trace windows are16069,16085–16086,16103,16131,
16354 and16420. Including each recovery episode's16085 branch sample gives
221 trace rows. Milestones start after a branch, so children do not re-emit
their checkpoint event. Terminal and event snapshots contain all2,048 RAM
bytes. The first-failure diagnostic is the first subsequent mode1/task3 sample
with engine6 or11; it does not certify that a prefix cannot be repaired.

Only experiment-specific definition, fixtures and compact regression evidence
belong here. Shared harness implementation and documentation are separate.
Exhaustive output belongs in ignored `local/experiments/E045/`. Existing E044
inputs, source evidence and pin sets remain unchanged. A mismatch is a tooling
failure to investigate, not permission to change inputs, widen a search or
reinterpret historical timing.

The required workflow, current progress, frame-rule scoring, WR setups,
verified toolchain/game code, acceleration reference and E006 hypotheses were
reviewed. No new physics hypothesis or untested game strategy is introduced.

## Commands and immutable definition

From the repository root, the offline checks do not launch an emulator:

```sh
python3 experiments/E045-harness-milestones/generate.py
python3 experiments/E045-harness-milestones/check_definition.py
python3 scripts/try_inputs_v2.py --config experiments/E045-harness-milestones/config.json --check
```

Only after the reviewed definition commit and explicit execution GO, run the
fixed regression once into a fresh output directory:

```sh
python3 scripts/try_inputs_v2.py \
  --config experiments/E045-harness-milestones/config.json \
  --out local/experiments/E045/regression-001 \
  --timeout 180
```

Verify that output without advancing gameplay, supplying the full40-character
clean launch commit that was reviewed before execution:

```sh
python3 experiments/E045-harness-milestones/verify_results.py \
  --run local/experiments/E045/regression-001 \
  --expected-commit FULL_REVIEWED_LAUNCH_COMMIT
```

The verifier compares36 terminal,49 milestone and221 trace snapshots with
historical RAM, checks3,400 watched field values, all movie/output/runtime
hashes, exact counters, milestone kinds/reference labels and both scoring
deltas. It requires clean source provenance matching the separately supplied
commit, rather than accepting the output's claimed commit as its own proof.

`definition.json` freezes `plan.json`, configuration, generation/checking code,
expected fixtures, historical evidence, runtime, ROM and toolchain. This
README, `experiment.json` and shared explanatory documentation are deliberately
outside runtime pins so findings can be updated without replacing the frozen
definition. No archived README workaround is needed.
