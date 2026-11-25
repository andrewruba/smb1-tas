# E009 — Grounded 8-4 reversal and return setup

**No gain within 2,922 screening trial entries (2,917 distinct movies).** The
code-backed skid effect is real and the terrain permits grounding. The best
successful grounded strategy reached water **9 frames later**, not earlier.
Pinned FCEUX replay confirms that water arrival at16728 and no axe by19000
with unchanged later inputs. The shared harness is unchanged. No record promoted.

## Hypothesis and source mechanism

Suppress the baseline 16503 turnaround hop so grounded `GetPlayerAnimSpeed` /
`ProcSkid` can clear low rightward speed and switch movement direction. Ordinary
non-swimming air movement skips this branch. Prepare braking, B/running state
and the return hop together while still loading water at camera3345.

See [E006 lead3](../E006-baseline-profile/HYPOTHESES.md#3-8-4-turnaround-exploit-grounded-skid-behavior)
and pinned `prg.asm:4735`, `5058–5097`. The state probes read RAM only and do not
patch the ROM or write game state. The direct observations below establish
movement effects consistent with the source branch; they are not instruction-
execution traces.

## What happened

All frames are consumed FM2 rows / after-frame observations in the native runner.
The unmodified control matches calibrated water readiness16719 and native
internal axe17867. The fastest grounded-water candidate was also replayed from
the original start in pinned FCEUX; its water timing and bounded failure to reach
the axe match the headless observation.

| Observation | Baseline | Remove turn hop only | Fastest successful grounded setup |
| --- | ---: | ---: | ---: |
| First grounded landing | 16501 | 16501 | 16501 |
| Water destination loads | 16515 | Not loaded in inspected turn | 16510 |
| First leftward motion after16500 | 16517 | 16511 | 16512 |
| Camera at reversal | 3345 | 3343 | 3345 |
| Pipe entry | 16549 | No water entry by16850 | 16558 |
| Water control-ready | 16719 | No match by16850 | 16728 |
| Internal axe with unchanged later inputs | 17867 | None by19000 | None by19000 |

Removing only A16503–16507 produces a safe grounded turn at Y128, six frames
sooner, but leaves the camera two pixels short of the required destination.
Moving braking one frame later and using B/LR setup loads the correct destination
five frames earlier and reverses five frames earlier. Those gains do not survive
the return: grounded acceleration leaves a slower return-jump state. Short hops
hit the pipe's side; a longer hold reaches its top, but enters nine frames late.
The best inspected candidate enters with raw speed233 (-23) versus baseline216
(-40). Its later original inputs also desynchronize; failure by19000 is a bounded
continuation result, not proof the altered route cannot finish.

## Independent FCEUX check

The retained `fastest-grounded-water.fm2` was replayed from the original start
in pinned FCEUX2.8.0 with NTSC/original PPU. The completed measurement reaches
water at **16728**, nine frames later than R000, and records no axe, displayed
finish or late ending through **19000**. Full-run savings remain unmeasured.
[Validation](evidence/fceux-grounded-validation.json) records hashes/settings;
[selected trace checkpoints](evidence/fceux-grounded-checkpoints.csv) preserve
the destination, pipe and water transitions. Reproduce with:

```sh
python3 scripts/measure_timing.py --movie experiments/E009-grounded-turn/candidates/fastest-grounded-water.fm2 --out local/experiments/E009/repro-fceux --limit 19000
```

An initial launcher attempt, `local/experiments/E009/fceux-grounded-001`, timed
out before producing any trace rows (zero-byte trace and log). That was a tool
startup failure, not a gameplay outcome. Its [failure metadata](evidence/fceux-startup-failure.json)
is retained separately; the completed `fceux-grounded-002` retry supplies the
measurement above. No input-search entry or game timing is counted for the
failed launch.

## Defined bounds and stages

Parent R000. Plan committed at `d7c35d8f2daee48b40b33148a7a9d92530e1afdb` before
trials; finite allowance6000. Shared branch state after16460; edit windows lie
within16483–16600. Every screening trial runs through16850 and requires the
calibrated complete water-ready RAM predicate from [TIMING](../../docs/TIMING.md).

1. **Initial grid:** brake16490–16496; B off/on; no LR or an LR pulse at brake+11;
   no turn hop; return hop16512–16536 in steps of2; hold1,6,12. A shifted return
   sequence places Down at hop+15. There are1092 parameter combinations plus
   remove-hop and no-op controls. Across two batches:1095 explicit entries.
   No changed candidate reached water.
2. **Adaptive follow-up:** inspect successful destination loading and failed
   return heights, then retain brake16492+LR and brake16494 without LR, both
   with B. Return hop16516–16538 step2; hold8,10,12,16,20; Down starts hop+16…30
   step2, length1 or5, excluding overlaps with held A. There are1824 combinations
   plus three batch no-ops:1827 entries. **161 changed entries** reach water;
   earliest16728. All changed arrivals are later than16719.
3. **Continuation:** baseline, no-op, remove-hop and fastest valid-water
   candidate through19000. Three additional explicit entries; neither changed
   candidate reaches the internal axe with unchanged later inputs.

The initial shifted Down sequence was too early for some longer return arcs;
the second stage independently varied it, so that limitation was tested rather
than treated as proof against grounding. These finite grids do not exhaust all
prior-facing setup, arbitrary alternating inputs or multi-hop strategies.

## Reproduce and evidence

```sh
python3 experiments/E009-grounded-turn/generate.py --phase initial --out local/experiments/E009/grid-001
python3 experiments/E009-grounded-turn/generate.py --phase followup --out local/experiments/E009/grid-002
python3 scripts/try_inputs.py --config local/experiments/E009/grid-001/batch-01.json --out local/experiments/E009/run-001 --timeout 120
```

Run each generated batch using a fresh output directory. Initial batches map to
run001/002; follow-up batches to003/004/005. For the selected continuation:

```sh
python3 scripts/try_inputs.py --config experiments/E009-grounded-turn/continuation.json --out local/experiments/E009/continuation-001 --timeout 120
python3 experiments/E009-grounded-turn/inspect.py --movie experiments/E009-grounded-turn/candidates/fastest-grounded-water.fm2 --out local/experiments/E009/fastest-inspection --end 16735
```

[Screening summary](evidence/screening-summary.json) records exact source/config/
ROM/runner/harness hashes, entry counts and timing distribution. All restoration
and repeated-baseline checks passed. Large configs, all candidate movies, raw
RAM results and logs remain under ignored `local/experiments/E009/`. Committed
traces preserve baseline, removed-hop and fastest successful water setup;
`candidates/` preserves the two changed movies. Source-dirty flags reflect
simultaneous isolated experiments; exact execution hashes identify the inputs.

Conclusion: the grounded branch can reverse earlier, but this tested family
loses on return speed and jump geometry. Preserve the state mechanism as a
possible component, not a discovered run-time improvement.
