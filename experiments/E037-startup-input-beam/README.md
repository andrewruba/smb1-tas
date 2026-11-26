# E037 — Arbitrary controller prefixes at both 8-4 entrances

## Definition before execution

Parent: R000, the original-start HappyLee warps movie, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
No trial has run. Root must commit this definition before giving GO. Root owns
git, generated progress and any original-start FCEUX verification. This local
experiment changes only controller inputs; it does not edit RAM, ROM, emulator
or shared harness code.

The required workflow, progress, scoring, trick setups, toolchain, verified game
code, acceleration reference, E006 hypotheses and harness documentation were
consulted. E034 and E035 close specific fixed timing families, not the broader
controller sequence space. E015's local full-state speed beam provides the
implementation scaffold. A custom worker is necessary because the standard
bounded harness enumerates fixed histories, whereas this experiment selects
one-frame branches adaptively while retaining complete emulator savestates.

## Source rationale and question

Verified `external/smb1-disassembly/src/prg.asm` exposes several ordered decisions:
`X_Physics` at 4991–5048 selects the running/walking cap from current ground/air
state, cached speed, movement direction and B/running timer. Facing/movement
disagreement doubles friction. `GetPlayerAnimSpeed` at 5055–5085 may clear speed
and force during a low-speed skid. A fresh A press and prior A state affect jump
acceptance; landing changes the next frame's cap selection. These are source
facts, not evidence that any new sequence is faster.

The first entrance has descending support at player Y80/96/112, decoded from
`L_CastleArea6` in `src/levels/objects.asm:89–92` and measured by E034. The final
entrance has a different ledge and no useful middle landing in E035. Arbitrary
short neutral/Left/Down/B/A combinations could reach a facing, fractional speed,
or contact state omitted by the earlier LR/RB schedules. That is the untested
hypothesis. The E034 braking bound applies only to recovery from its particular
late middle-ledge contact, not all possible input prefixes.

## Exact bounds

`plan.json` is authoritative. Run exactly two windows from the unchanged parent:

| Window | Branch after | Inclusive horizon | Length | Worst-case adaptive expansions |
| --- | ---: | ---: | ---: | ---: |
| First entrance | 15223 | 15305 | 82 | 335,872 |
| Final entrance | 17589 | 17626 | 37 | 151,552 |
| Total | | | 119 | 487,424 |

Every retained state tries all 32 combinations of R, L, Down, B and A at the
next frame. In the native/FM2 mask convention these are bits 128, 64, 32, 2, 1.
Simultaneous L+R is retained. No Up, Start or Select is introduced by this
five-button family; existing other movie rows and controller 2 are preserved.
The source parent masks within both windows are asserted to belong to this
action set. Reset/power commands are rejected within the searched windows.

Beam width is 128. Candidates are sorted by X + 3·signed_speed/16, then X, then
lexicographic raw input history. Keep at most one node per exact selected physics
bucket. The bucket includes state, facing, movement direction, Y/high byte,
vertical speed and fractions, both vertical forces, horizontal speed/force/
fraction, cached speed/friction/running state, previous A/B, saved input,
collision flags, side timer and relative camera position. Exact addresses are
in `plan.json`; no coarse Y or fraction rounding is used.

Identical 2 KiB RAM snapshots within a layer are merged before ranking. This is
a pruning heuristic, not proof of equivalent complete emulator states. Every
branch itself restores a full emulator savestate. First restore of each parent
checks all RAM and the emulator frame counter; every later child restore checks
the counter. The exact R000 path is protected in every layer, replacing the last
retained node if necessary, so the width remains at most 128.

Eligibility is world 7, level 3, mode 1, task 3, engine 8, player Y high byte 1.
This limits continued search to active startup play. A generated ineligible state
with a positive X lead is separately archived for review rather than claimed as
a valid route gain. There is no claim that this eligibility filter, RAM merge,
bucket selection or width is exhaustive.

The total ceiling is 500,000 one-frame adaptive expansions, with the tighter
487,424 sum enforced by the two window ceilings. The first layer has only one
parent and later layers may retain fewer states, so actual counts may be lower.
There are additionally two original-baseline continuations per window (direct
and repeated) for controls; these are not counted as new adaptive inputs. No
automatic repair, widened beam, changed ranking or additional parameter pass is
authorized by this definition. Conditional explicit trials: zero.

## Retention and scoring

Keep every unique eligible generated prefix with positive X delta, positive
score delta, or faster signed horizontal speed than same-frame R000 in the
ignored `useful.csv`, including prefixes pruned from the beam. Exact mask
histories make those states reproducible without storing savestates in git.
Save each layer's best-X and best-score history plus the top 32 terminal
histories as full original-start movies. Movies ending their edit window early
resume the inherited inputs afterward; exporting them adds no emulator trials.
Layer logs distinguish generated and retained frontiers so pruning cannot hide
an observed local gain.

An intermediate lead or different momentum is a repair gate, not a measured
time saving. First-room normal pipe geometry requires a 2.4375px lead on old
frame 15746 to enter one frame earlier; score correct second-room control before
15917 through the full pipe transition. Final-room ordinary axe geometry requires
a 1.4375px lead at the earlier contact opportunity. Its final score is the E001
calibrated displayed axe endpoint before 17868, not an internal victory byte or
the later ending screen. Any continuation family must be written and committed
separately before trials. Any promoted record requires original-start pinned
FCEUX playback and calibrated full-run timing.

If neither window reveals a useful lead or changed momentum, preserve the
bounded negative and stop this definition. Do not claim global startup optimality.

## Reproduction and provenance

```sh
python3 experiments/E037-startup-input-beam/search.py --check
# After definition commit and root GO only:
python3 experiments/E037-startup-input-beam/search.py --out local/experiments/E037/startups-001
```

`--check` validates the exact masks, bounds and parent without emulation.
`definition.json` pins configuration, worker, driver, source and scaffold hashes;
the execution driver rejects changed pinned files. Each run records commit/dirty
state, tool and input hashes, both job files, exact expansion counts and output
hashes. The baseline is repeated afterward with every frame's full RAM and
counter checked against the direct baseline. This control verifies restoration,
not cross-emulator timing. Bulk logs and all unselected movies remain local.
