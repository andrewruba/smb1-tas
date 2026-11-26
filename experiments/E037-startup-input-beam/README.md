# E037 — Arbitrary controller prefixes at both 8-4 entrances

## Completed result: no gain within the defined search

The two beams completed 473,152 adaptive expansions. Their frontiers briefly
lead by 1/8 px, then tie R000 at the startup endpoints. After continuation
definition commit `f081879`, the four fixed longer entries completed as well.
Neither selected peak movie preserves its local lead or reaches the internal
axe by frame 17950. No repair grid was run and no record gain is claimed.

The first peak's exact trajectory gains 1/8 px on 15256–15257, falls behind on
15259, and trails by 1.1875px on 15263 and 16.9375px on 15305. It replaces the
original Left preparation with Right, retaining facing 1 instead of facing 2.
That gives a slightly higher immediate speed but loses the doubled-friction
acceleration during the next airborne frames. At the inherited Down input on
15747 it is stopped at X328.125/Y144, speed 0, in the first room. The pipe entry
does not trigger: engine remains 8 throughout the checked continuation, and the
correct second-room state never appears by 17950. R000 reaches it at 15917.
This is a failed inherited route, not a death or an earlier room transition.

The final peak behaves similarly: 1/8 px ahead on 17614–17615, behind from
17617, and 2.75px behind at the same landing frame 17626. Its speed there is 35
versus R000's 40. It remains in engine 8 and never reaches the internal axe by
17950. The two inherited no-op controls reach that internal event at 17867.
That event is a diagnostic; the calibrated displayed endpoint remains 17868.
No new calibrated finish or whole-run FCEUX result is claimed.

Root's original-start pinned-FCEUX replay of the final peak confirms the local
mechanism. Full 2,048-byte branch RAM at 17589 matches the saved E035
original-start branch control. On 17590–17626, all 72 native-observer fields
agree exactly: 37 frames, 2,664 values, zero mismatches. This selected comparison
does not validate every beam state, the first-peak movie in FCEUX, or full-run
timing. Both native jobs and both unchanged observers passed their restoration
and repeated-baseline controls.

`evidence/summary.json` separates adaptive expansions, four explicit longer
entries, four exact-history re-observations and automatic controls. The layer
CSVs retain the entire generated/retained frontier envelope. `frontier-peaks.csv`
and the two selected FM2s preserve the useful transient; `checkpoints.csv` and
`continuation.json` distinguish each actual trajectory from that envelope.
`beam-run.json` pins the original definition, execution and candidate hashes.
FCEUX validation, comparison fields and branch-reference hashes are also retained.
`catalog.py` reconstructs and checks these compact artifacts without emulation.
The complete useful-prefix archives remain local for any later relevant idea.

```sh
python3 experiments/E037-startup-input-beam/catalog.py --write
python3 experiments/E037-startup-input-beam/catalog.py
```

This closes the bounded beams and selected inherited continuations. It does not
prove startup optimality; pruning, eligibility and the finite horizons remain
explicit limits. No surviving lead or new useful contact justified another repair
family in this experiment.

## Beam result and exact continuation gate

After definition commit `24d649d`, both native windows completed: 328,736
first-room expansions and 144,416 final-room expansions, 473,152 total. All
baseline protection and repeated per-frame RAM/counter checks passed. Terminal
X ties R000: 195.0625 at 15305 and 4202.5625 at 17626. Neither window generated
an ineligible state with a leading X position.

Both generated frontiers briefly lead R000 by 1/16, 1/8, 1/8 and 1/16 px over
four frames: 15255–15258 in the first room and 17613–17616 in the final room.
The useful archives retain 1,178 and 256 prefixes respectively. The earliest
1/8-pixel peaks occur at 15256 and 17614, both with speed 28 rather than R000's
27. No terminal exported history has a positive-prefix ancestor in these saved
archives; the leading paths were eventually pruned. A frontier is not a single
trajectory, so the exact retained peak movies require longer playback before
describing their individual loss of the lead or later outcome.

The next gate is defined before execution in `continuation-plan.json`,
`continue-first.json` and `continue-final.json`. Run exactly four fixed entries:

- First-room inherited no-op, branch 15223, through 17950.
- Earliest first-room 1/8-pixel peak prefix through 15256, then the unchanged
  original suffix through 17950.
- Final-room inherited no-op, branch 17589, through 17950.
- Earliest final-room 1/8-pixel peak prefix through 17614, then the unchanged
  original suffix through 17950.

These are two full movies already exported by the beam plus two original
controls, replayed to a longer horizon. They add four explicit continuation
entries, zero adaptive expansions and no repair grid. Each shared-harness job
also performs its two automatic baseline controls. The target is world 7,
level 3, mode 2, task 0: the internal axe transition, a diagnostic distinct from
the calibrated displayed finish. Use the unchanged E028 observer on the same
four histories to inspect exact startup lead loss, correct first-room destination
and final internal axe. Re-observation introduces no new input histories.

No additional repair is earned unless a lead survives startup or the exact
continuation reveals a relevant new contact state. Any further family must be
written and committed before trials. Root will independently replay the final
peak from original start in FCEUX and record 17589–17626, including the branch
and the post-peak startup frames. No longer continuation or FCEUX result is
claimed at that definition stage; completed results are reported above.

```sh
python3 experiments/E037-startup-input-beam/generate_continuations.py
# After continuation-definition commit and root GO only:
python3 scripts/try_inputs.py --config experiments/E037-startup-input-beam/continue-first.json --out local/experiments/E037/continue-first-001 --timeout 180
python3 scripts/try_inputs.py --config experiments/E037-startup-input-beam/continue-final.json --out local/experiments/E037/continue-final-001 --timeout 180
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E037/continue-first-001 --out local/experiments/E037/observed-first-001 --end 17950
python3 experiments/E028-transition-discovery/observe.py --run local/experiments/E037/continue-final-001 --out local/experiments/E037/observed-final-001 --end 17950
python3 experiments/E037-startup-input-beam/verify.py --movie experiments/E037-startup-input-beam/candidates/final-peak.fm2 --out local/experiments/E037/fceux-final-001 --start 17589 --end 17626
```

## Definition before execution

Parent: R000, the original-start HappyLee warps movie, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
At definition time no trial had run; root committed it before GO. Root owns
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
