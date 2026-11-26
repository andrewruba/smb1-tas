# E040 — Pair higher camera separation with threshold recovery in early 4-2

## Definition before execution

**40 controller-input entries; no trials have run.** Root reviews and commits
this definition before GO. Each of four exact E008 movies supplies its own
original-start state after 6814; the horizon is 6843. The unchanged bounded input
harness runs the inputs, and an experiment-local read-only observer repeats the
same jobs at the same horizon. No ROM, RAM, registers, shared tools or emulator
are edited. This concerns the early contact and recovery only; the parked late
roof investigation is outside the plan.

The workflow, scoring, verified code/toolchain, acceleration reference and E006
hypotheses were read, together with E008/E017/E026 outcomes. The baseline record
remains R000; the local comparator is E017's completed nine-frame 4-2 gain.

## Why this small pairing is distinct

E008's corrected contact grid preserved six changed states with speed 40 and
camera separation at least 132 px. E017 applied its threshold recovery family to
only the original top route and the fastest of those states. The three later
release states below were continued with ordinary inherited recovery, but never
paired with E017's facing/threshold hop. E026's coin/foothold families instead
start from R000's different early history and do not test this pairing.

`parents/exit6799.fm2` through `parents/exit6802.fm2` are complete original-start
movies reconstructed from the committed E008 top-route parent and the exact
corrected contact macro `j6774-h11-b8-t6791-eEXIT`. `inputs.json` records every
source and output hash, reconstructed input edits and the original source-run
qualification (`d7c35d8`, dirty=true). Attribution remains in E008's
[source.json](../E008-4-2-top-route/source.json); the derived controller segment
originated in the cited SMBistic submission, not new E040 work.

| Parent exit | Existing X at 6843 | Camera | Separation | Purpose |
| --- | ---: | ---: | ---: | --- |
| 6799 | 556.5 | 424 | 132.5 | Known fast recovery control |
| 6800 | 555 | 422 | 133 | Small added separation |
| 6801 | 553.5 | 419 | 134.5 | Intermediate tradeoff |
| 6802 | 552 | 417 | 135 | Largest selected separation |
| E017 comparator | 558.9375 | 426 | 132.9375 | Speed 40, grounded Y112 |

The `t6790` later-release counterparts have lower X and separation than the
selected `t6791` counterparts. This is selection by two measured coordinates,
not full-state dominance: their force/contact histories may differ. They are
not added to this bounded pilot. Neither E026 parent is silently transplanted.
E008/E017 diverge from R000 at 6585, before the contact window; all four selected
parents share that E008 prefix but differ before the 6814 branch.

The expected payoff is modest. If the ordinary 2.4375 px recovery gain transfers,
the three later parents still trail E017 by 1.5/3/4.5 px. Additional separation may
help a later setup, but is not already a timing gain. In particular,
`VerticalPipeEntry` keeps calling `ScrollHandler` with saved movement, so a few
extra pixels do not make nonzero entry scroll harmless.

## Exact inputs, counts and benchmark

For each exit `e` in 6799–6802, use branch 6814 and end 6843:

- One inherited no-op.
- One-frame Left+B at `e+17`, `e+18` or `e+19`.
- Immediately follow that preparation with Right+B+A held 1, 2 or 4 frames.
- Preserve every other parent input, including Up at 6837, opposite directions,
  controller 2, reset history, headers and the entire following suffix.

That is `4 × (1 + 3 × 3) = 40` explicit entries, including four inherited
controls. The four harness jobs also perform eight automatic baseline/restore
controls. The observer replays the 40 exact entries and eight automatic controls;
these are unchanged observations, not additional input variations. No horizon
extension, alternative prep, additional parent or conditional trial is included.

The fast-parent case `p6817-h1` is **byte-identical to the complete retained
E017 `recovery-hop-fast.fm2`**, SHA256
`515fd8c3a2e54d98acc071031e758d4d6f8721da35d6414c63d265fdc8aa1474`.
The generator asserts that identity, so the fallback extra benchmark entry is
unnecessary. Existing E017 evidence supplies 29 samples at 6815–6843 across 27 RAM
fields, retained in `evidence/benchmark.csv`. The new observer must reproduce
all those values for this exact case before changed outcomes are interpreted.
`source-evidence.json` pins the original evidence and its provenance.

The relevant source order is explicit: `PlayerPhysicsSub` chooses a fresh jump
from cached absolute speed; the >=25 branch permits running acceleration in air
(4910–5048). Ground movement overwrites facing, while airborne movement retains
it (4735–4802). A separate Left preparation can preserve the facing mismatch
that doubles friction. Combining A with that preparation can skip the grounded
facing update. These are source facts; which timing works for each delayed
contact is the pilot's question.

## Scoring and stopping rule

Observe every frame's exact X/fraction, camera separation, signed/current/cached
speed, force, facing/moving direction, vertical motion and fractions, grounding,
collision bits, side timer, saved input and destination. Report first speed 40
after the branch as a diagnostic, alongside the complete endpoint state.

At 6843, compare with E017 X558.9375, separation 132.9375, speed 40 and grounded
Y112 in the correct underground area. **Retain every strict Pareto improvement,
including any positive fraction**, when X, separation and speed are no worse
and the geometry is comparably viable. Retain live nondominated states within
separate vertical/contact classes too, while marking their geometry incomparable
until a continuation establishes it. A slower state with higher separation
alone is a measured tradeoff, not sufficient justification for more trials.

The following strong gates justify preparing a bounded continuation:

- X>=561.4375 with separation>=132.9375 and speed 40 in viable upper-passage
  geometry; or
- X>=558.9375 with separation>=135.4375 and speed 40 in that geometry.

These are useful screening thresholds, **not minimum fractions worth retaining**.
A smaller distinct positive result may justify a source-backed finite followup
definition. No followup input search is silently added here. Stop after this
pilot and unchanged observations if no competitive positive state or concrete
new mechanism survives. Do not broaden the grid merely because capacity exists.

Any later repair must preserve the benefit through the middle route and score
correct warp readiness before 7238, followed by playable 8-1 before 7933. The
previously measured conditional gate is final warp-pipe entry by 7710 and timer
load by 7766, predicting 8-1 at 7912 only with the same phase/loading assumptions.
A final record still requires original-start pinned FCEUX playback and the
calibrated displayed finish before 17868. This pilot claims no timing result.

A separate read-only distance check sharpens the later gate: E017 is at
X1303.875 on 7141, already speed 40. Zero saved scroll at source-pipe entry 7159
requires integer X>=1348 on the preceding frame. Even the optimistic maximum
of 2.5 px per frame therefore requires X7141>=1305.5, a surviving gain of at least
1.625 px. That necessary bound assumes the same pipe/loading route and ignores
braking costs; it is not sufficient. It reinforces why a slower higher-offset
state alone cannot establish the required four-frame saving, while smaller
Pareto gains still deserve retention for possible composition.

## Reproduction after review and GO

`generate.py` checks all complete parents, configurations and candidate hashes
without running gameplay. `check_definition.py` additionally checks the pinned
source, shared harness, native runner, observer and benchmark evidence. Parent
reconstruction does not require the ignored downloaded third-party movie.

```sh
python3 experiments/E040-offset-recovery-coupling/generate.py
python3 experiments/E040-offset-recovery-coupling/check_definition.py
# Repeat the following after GO for e=6799,6800,6801,6802 with fresh output names:
python3 scripts/try_inputs.py --movie experiments/E040-offset-recovery-coupling/parents/exit6799.fm2 --config experiments/E040-offset-recovery-coupling/configs/exit6799.json --out local/experiments/E040/exit6799-001 --timeout 180
python3 experiments/E040-offset-recovery-coupling/observe.py --run local/experiments/E040/exit6799-001 --out local/experiments/E040/exit6799-observed-001
```

The observer verifies complete restored RAM/frame counters and repeated baseline
trace/terminal RAM. Candidate exports start from their own original parent;
no common artificial state is used across jobs. Full dumps and trial movies stay
under ignored `local/experiments/E040/`. Only selected movies and compact honest
evidence are retained after execution. Root owns git, generated progress,
independent FCEUX and record promotion.
