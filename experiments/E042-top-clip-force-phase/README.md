# E042 — Prepare early top-clip force without changing approach motion

## Definition before execution

Nine fixed controller histories, branch after 6758 and observe through 8000.
The parent is E017's complete `coast-nine-frame-retimed.fm2`, SHA256
`d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d`.
Its measured wrong-warp readiness is 7238 and playable 8-1 is 7933. This retimed
suffix is section-validated; it is not represented as an independently verified
full-run record. No E042 gameplay has run. Root reviews and commits before GO.

The required workflow, progress, scoring, trick setups, toolchain, verified game
code, acceleration reference and E006 hypotheses were read. The existing bounded
harness suffices; the unchanged E026 read-only observer replays the exact job at
the same horizon. No game state, ROM, shared tool or emulator is edited.

## Actual uncovered window and predicted gate

The original-start FCEUX trace in
`local/experiments/E017/physics-camera-recovery-001/trace.csv` records the shared
top-route history. At 6758 Mario is X401.75/Y176, grounded, raw speed40, force184,
cached speed40, facing1/moving1, collision255 and running timer0. The full input
history through 6774 is byte-identical between that trace's `recovery-hop-top`
movie and this full parent, including commands and controller two.

Frames 6759–6766 all execute airborne movement: fresh A starts jumps on 6759
and 6763; 6762 and 6766 land after their airborne movement. The other four frames
start airborne. Each currently includes Right. Retaining B/A while removing
Right is predicted to skip friction without changing capped speed40, jump
edges, facing, vertical motion or camera. Grounded rows 6767 onward stay intact.

The source gate is specific. Each omitted Right skips a 228/256 force addition.
For **k6**, source arithmetic predicts force72 at 6768 instead of160, then force216
before Left6773 instead of48. That Left uses friction208: `216−208` keeps speed40
and force8, whereas the existing `48−208` borrow leaves speed39 and force96.
The direction-neutral jump6774 can retain speed40; both39 and40 select the same
>=28 jump category. These are predictions, not newly observed states.

Relevant source branches are ground/air movement4735–4802, cached jump and
friction selection4910–5048, animation/friction5058–5135 and horizontal
movement6487–6537 in the verified `prg.asm`. The first gate checks movement
equality through 6772, then the predicted speed40 on 6773–6774. Fractional force
and deliberately changed saved input are reported separately.

A read-only review of 80 E008/E017/E018 run manifests found no isolated early
directional/neutral force probe on this prefix. E008 clip grids branch at6768
and edit6771 onward; E017 recovery edits6817 onward and late jump/coast work
begins7105/7110; E018 force work begins7067. E008 did test five wholesale source
transplants shifted−2…+2 over6585–7175. Those varied earlier history but did not
isolate this position-preserving force hypothesis.

## Exact family and evidence controls

`k0` inherits the full parent. For each k from1 through8, remove **only Right**
on consecutive frames6759 through6758+k. Preserve B/A and every other bit,
including simultaneous directions, all commands, controller two, headers,
unlisted rows and the entire following suffix. The generator asserts Right
exists on every affected row, the traced prefix matches, and no reset appears
inside the horizon. It reconstructs all nine complete movies and records hashes.

There are nine explicit entries, eight changed, plus two automatic harness
controls. The observer repeats the same nine inputs and two controls through8000;
it adds no candidate or horizon. Both workers restore complete native states,
check branch RAM/frame counters and repeat the inherited continuation. The
wrapper also requires all ten harness/observer terminal RAM snapshots to match.

`evidence/prefix.csv` is a 17-row extract of existing FCEUX evidence, with37
normalized RAM fields over6758–6774. `source-evidence.json` pins its trace,
validation, aliases and the later native parent probe. The observer checks
the16 post-branch inherited samples (592 values), independently computes the
correct8-1 target frame from its trace and compares it with each harness result.
The inherited target must reproduce7933. The early trace and later parent probe
are existing evidence; neither is a new E042 trial.

## Score and follow through

At6843 compare X, camera separation, signed speed and viable contact geometry
against the inherited parent: X558.9375, camera426, separation132.9375, speed40,
groundedY112. Retain strict fractional Pareto gains in comparable geometry and
distinct useful contact states separately. A positive early state is not rejected
just because the inherited suffix fails; it can earn a separately committed
finite repair. The tested family itself contains no repair or contact retiming.

The harness target is correct playable8-1: world7, level0, mode1, task3, engine8,
area type1, pointer48 and entrance0. Score first target before7933, not just an
earlier local collision or pipe entry. Any actual earlier correct transition
earns full-route completion and independent original-start FCEUX/timing, with
the calibrated displayed finish scored against17868. No gain is claimed here.

Stop after the nine entries and unchanged observation. Neither a broad phase
grid, modified clip, recovery hop nor longer horizon is silently included.
The parked late-roof investigation remains outside this early-contact task.

## Reproduction after review, commit and GO

```sh
python3 experiments/E042-top-clip-force-phase/generate.py
python3 experiments/E042-top-clip-force-phase/check_definition.py
python3 scripts/try_inputs.py --movie experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2 --config experiments/E042-top-clip-force-phase/config.json --out local/experiments/E042/pilot-001 --timeout 180
python3 experiments/E042-top-clip-force-phase/observe.py --run local/experiments/E042/pilot-001 --out local/experiments/E042/pilot-observed-001
```

Full trial dumps and movies stay under ignored `local/experiments/E042/`.
Root owns git, generated progress, independent FCEUX and promotion.
