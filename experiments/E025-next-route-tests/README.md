# E025 — Earlier contact and route geometry

Execute [the reviewed research queue](../../docs/NEXT_RESEARCH.md) from commit
`c46eb74`, authorized after the plan. R000 remains the17,868-frame displayed-axe
benchmark. All gameplay interventions are controller inputs, preserving opposite
directions, original reset and controller2. Observers only read game state;
branches restore complete emulator savestates. No shared tools, ROM, emulator
or prior evidence changes are required.

## Execution status

The [wall pilot](wall/README.md) is complete: all 14 entries ran, and none of
12 new approaches passed the earlier-contact gate. Two original-start FCEUX
replays confirm the failure mechanisms and match the native traces. No wall
repairs were run; water and full-run timing were not measured.

The [roof map and first 28 probes](roof/README.md) are complete. The map matches
140 full RAM snapshots between emulators; three selected changed movies also
match in original-start FCEUX. Observed pipe landings are too far right, while
full-speed run-offs hit the right wall. Four remaining initial entries test
last-grounded facing before the earlier fall; no return repairs have run.

The [fresh lead observations](fresh/README.md) found no castle allocation setup.
The 17-entry coin pilot also failed its gate: every changed jump hits the wall
before collection. Independent replay of its closest case matches the native
trace. Evidence archiving and the final four roof probes remain in progress.
The bounds below are the original pretrial plan, not claimed results.

## Bounds and decisions before execution

- **Wall:**14 entries (12 paired launch/contact variants plus R000 and E018
  higher-arc controls), branch16070/end16420. Continue only on real grounding
  by16162, accepted fresh jump16163, Y≤71 at16168 without extra side ejection.
  Up to256 separately defined repairs only after that gate. Score correct room
  before16354, then repaired water and displayed finish before17868.
- **Roof:** first observe/map the retained E017 retimed movie around7526–7665.
  Define at most32 ascent/drop entries only after the map, then up to256 return
  repairs only for a useful distinct route/landing outside E018's failed bound.
  Score correct playable8-1 before7933. Pipe7710/timer7766/8-1 at7912 is conditional
  on the same loading path and interval phase, not a guaranteed saving.
- **Fresh leads:** read-only castle allocation and coin/solid observations on
  existing route movies. Each earns at most64 input entries only after concrete
  useful geometry/state is established. Castle replacement alone does not skip
  the castle walk; coin collection skips only remaining checks that frame.

The maximum is686 explicit entries including configured controls, changed
continuations and repeated horizons. Automatic restoration controls and unchanged
movie observations are separate. Unused bounds are not quotas. No beam search.
Each arm must commit exact parents, masks, branch, horizon, scoring and count
before its trial family. Stop breadth on an earlier correct section and prioritize
its continuation and independent original-start pinned FCEUX verification.

## Parents and source

R000 FM2 SHA256:
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
Wall control: E018 `wall/candidates/higher-arc-near-miss.fm2`, SHA256
`be832ddd28086a5444d3cbd5ebaf65b611d9ceedaffb9ced78929644ee4d0640`.
Roof parent: E017 `camera/candidates/coast-nine-frame-retimed.fm2`, SHA256
`d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d`.
The reviewed plan pins the additional E016 castle diagnostic parents.

Read the required workflow, scoring, setup, code/acceleration and baseline
hypothesis references before designing the families. Relevant verified source:
input/movement4357–4420; fresh jump4910–4933; collision11149–11233 and11547–11589;
warp activation3118–3137 and pipe selection11497–11545; castle allocation3317–3331,
empty-slot search3472–3482, and remaining castle walk4654 onward.

Source predicates guide hypotheses, while emulator evidence decides whether
the proposed input reaches them. Retain selected movies and compact outcomes
under this experiment; bulk traces, states and media stay under ignored
`local/experiments/E025/`. No promotion without calibrated original-start full
FCEUX replay and actual run-time gain. Vine E019–E024 results remain preserved.
