# E042 ledge repair — advance one fresh jump

## Completed result

All four entries completed from clean commit `112ecbb`. The earlier A6951 is
accepted in both changed movies: Y107/state1/raw40, versus the inherited falling
state atY112. The0.125/0.3125px leads and raw40 survive through6983. Both land on
6971, one frame earlier than E017, but step off the next ledge on6983 before the
inherited A6984. That jump is rejected; side collision follows6991. Neither
changed movie reaches the source pipe or correct8-1 by8000.

All408 historical values, six complete terminal RAM pairs and six independent
target comparisons match. `candidates/k1-a6951.fm2` and `k2-a6951.fm2` retain the
repaired prefixes. The original first-ledge definition remains intact; only
this README adds outcomes. `catalog.py` checks its18 pins against commit112ecbb,
reconstructs all four histories and verifies the retained lead through6983.
Compact results, checkpoints and source hashes are under `evidence/`.

```sh
python3 experiments/E042-top-clip-force-phase/ledge/catalog.py
```

The separate `../ledge2/` definition addresses only the next observed jump edge.
No second-ledge trial was included in this first-ledge run. The reproduction
commands below describe the original pre-execution checkout; its original
`check_definition.py` intentionally rejects later README outcome edits.

## Original definition

Four entries only: the complete retained k1 and k2 parents each supply a separate
original-start branch after6950. For each, test an inherited noop and move only
the A press from6952 to6951, retaining Right/B and every other input bit and byte.
End at8000 with the same correct playable8-1 predicate as the pilot. Root
reviewed and committed this definition before the first-ledge GO.

This is a measured failure, not a generic retiming grid. At6951 the original
E017 parent is X828.9375 and grounded; k1 is829.0625 and k2 is829.25, already
falling. Their inherited fresh A6952 is rejected, both hit the next wall at6960,
and die at7135 before reaching the source pipe. `CheckForJumping`/`ProcJumping`
at4910–4933 require the grounded state when fresh A is processed. Moving A one
frame earlier tests that exact lost opportunity. This prediction remains untested.

`generate.py` checks all four unique complete histories, pinned parents and
harness, original A absence/presence, reset-free horizon and complete byte
preservation outside the two A bits. No common artificial state is shared between
k1 and k2. There are four explicit entries, four automatic harness controls and
four observer controls. The unchanged E026 observer replays exactly the same
inputs through8000, adds no new candidates, checks full-state restoration and
repeated baselines, and compares all three terminal RAM states per parent.

The compact control extract contains four existing pilot frames per parent
(6951,6952,6960,8000), totaling408 historical field values. The observer must
reproduce the appropriate204 values for each inherited control and independently
match all target frames reported by the harness. The existing source commit and
hashes are in `plan.json`; none of these control observations is a new trial.

First check actual jump acceptance on6951, then surviving X, camera separation,
speed and geometry through7141. E017 is X1303.875 there, with source-pipe entry
7163 and correct warp readiness7238. Report pipe entry, saved scroll and actual
destination, not engine3 alone. Correct playable8-1 requires world7/level0,
mode1/task3/engine8, area type1, pointer48 and entrance0, and must beat7933 for a
section improvement. An earlier correct transition earns full-run repair and
independent original-start FCEUX/timing; a useful prefix needing a pipe brake
earns a separately committed finite definition. No extra trial is included here.

```sh
python3 experiments/E042-top-clip-force-phase/ledge/generate.py
python3 experiments/E042-top-clip-force-phase/ledge/check_definition.py
# After root commits and gives GO, run separately for k1 and k2:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/candidates/k1.fm2 --config experiments/E042-top-clip-force-phase/ledge/configs/k1.json --out local/experiments/E042/ledge-k1-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/ledge/observe.py --run local/experiments/E042/ledge-k1-001 --out local/experiments/E042/ledge-k1-observed-001
```

No timing gain is claimed. Root owns git, generated progress and FCEUX. The
parallel `height/` definition is a separate bounded contact question, and its
inputs are not combined with this family.
