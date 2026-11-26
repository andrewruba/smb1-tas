# E042 second ledge — preserve the repaired fractional lead

Four entries only, defined before trials. Each retained first-repair full movie
(`ledge/candidates/k1-a6951.fm2` and `k2-a6951.fm2`) supplies a separate
original-start branch after6982. Test its inherited noop and move only A6984 to
A6983, retaining Right/B and every other byte. End at8000 with the established
correct playable8-1 predicate. Root reviews and commits before GO.

The first repair already starts the jump on6951 and preserves raw40 and the
original0.125/0.3125px X leads through6983. It lands6971 rather than the E017
parent's6972. At the next ledge, E017 is still grounded atX908.9375 on6983, while
the repaired parents at909.0625/909.25 are falling. Their A6984 is rejected and
both hit the wall6991. The new two-bit edit tests this observed second loss of a
grounded jump opportunity. It does not shift the rest of the route.

`CheckForJumping`/`ProcJumping` at4910–4933 require fresh A while grounded. The
generator verifies A6982 and A6983 are absent, A6984 is present, no reset occurs
in the horizon, and only the two declared A bits change. It pins four distinct
complete movie hashes and preserves all earlier repairs, headers, controller2
and the complete following suffix. No artificial shared state is used.

The two jobs contain four explicit entries and four automatic harness controls.
The unchanged E026 observer replays those exact histories and four controls,
with no new inputs or extended horizon. It restores full native states, checks
RAM/frame-counter restoration and repeats baselines. Per parent, four historical
frames (6983,6984,6991,8000) contribute204 field comparisons; all three terminal
RAM states and independently computed target frames must match the harness.
The parent movie hash and path distinguish the otherwise identical configs.

Score actual A6983 acceptance, preserved X/camera separation and geometry through
7141, then actual source-pipe/room events. The current E017 comparator at7141 is
X1303.875/Y84; an older coast setup'sY64 is not this parent. Reference source-pipe
entry is7163 and correct warp readiness7238. Correct8-1 requires world7/level0,
mode1/task3/engine8, type1, pointer48 and entrance0, and must beat7933. Report the
first subsequent failure precisely if the inherited continuation still fails.

Stop at these four entries. A later useful state can earn another separately
defined finite repair; an earlier correct8-1 earns full-finish repair and
independent original-start FCEUX/timing. No additional trial is automatic and
no timing gain is claimed at definition.

```sh
python3 experiments/E042-top-clip-force-phase/ledge2/generate.py
python3 experiments/E042-top-clip-force-phase/ledge2/check_definition.py
# After review, commit and GO; run separately for k1 and k2:
python3 scripts/try_inputs.py --movie experiments/E042-top-clip-force-phase/ledge/candidates/k1-a6951.fm2 --config experiments/E042-top-clip-force-phase/ledge2/configs/k1.json --out local/experiments/E042/ledge2-k1-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/ledge2/observe.py --run local/experiments/E042/ledge2-k1-001 --out local/experiments/E042/ledge2-k1-observed-001
```

First-ledge and pilot inputs/evidence remain intact. Root owns git, generated
progress and serialized FCEUX; the separate height family is not combined here.
