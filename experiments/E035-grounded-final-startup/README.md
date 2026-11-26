# E035 — Grounded acceleration at the final entrance

## Hypothesis and objective

Parent is R000, original-start movie SHA-256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The goal is a displayed finish before17868, with internal axe before17867;
this last section has no ordinary21-frame ending gate. No gain is assumed.

The verified `prg.asm` ground/physics/animation branches (4735–4745,
4991–5084) select acceleration from prior facing and movement, then update
facing. Grounded Right+B after Left+Right can use both the running cap and
doubled acceleration. Alternating a facing-setting input and Right+B could
outperform the initial walking-capped airborne phase, if the entrance pipe
provides sufficient support. Below cached speed11, mismatched directions can
reset speed; LR also selects the walking cap. These are explicit possible costs.

E004 always attempted its initial hop17590–17594. E017 fixed that early hop
and enumerated the landing window17611–17613. This experiment instead omits
the initial hop and varies grounded run/facing pulses before a later hop.
It tests a different prefix, not a claim that the previous local results are wrong.

Baseline final axe collision is already at the first horizontal foot overlap:
17866 X4802.5625,17867 X4805.0625, right-foot offset12, axe tile starts4816.
Thus a vertical-only change cannot advance ordinary contact from17867 to17866;
at least1.4375px of earlier X progress is required with this tile and size.
This is a source/trace inference; it does not exclude another position update.

## Reproduction and search bounds

Use pinned ROM/nesl/settings from `toolchain.json`, unchanged shared harness.
Branch after17589 (first normal control, X4152/Y144, speed/force/fraction0).
Both controller streams and reset prefix are preserved; all edits are pad1
buttons, including simultaneous directions. No RAM/ROM/register writes.

`generate.py` defines254 entries including one inherited no-op and one steady
grounded run control. All changed policies use LR17590 then RB by default.
Pulse starts17598–17604; patterns LR/RB, LR/RB/RB, L/RB. Each pattern runs
through17626, or ends with a one-frame Right+A hop at start+2 through start+12
followed by Right. Original inputs resume17627. The initial horizon17950
includes the entire final room and calibrated internal axe predicate.

Observe intermediate17626 X/velocity/Y/grounding as well as target time.
Do not reject an intermediate position lead solely for failure of inherited
later jumps: define and commit up to256 repair entries if a useful lead occurs.
Different vertical states without a lead may also merit source-backed repair;
define that extension explicitly before execution. Any promising finish must
replay from original start in pinned FCEUX and pass calibrated visual timing.

```sh
python3 experiments/E035-grounded-final-startup/generate.py
python3 scripts/try_inputs.py --config experiments/E035-grounded-final-startup/ground.json --out local/experiments/E035/ground-001 --timeout 180
```

The per-frame observer, if used, will replay unchanged completed job inputs
with full-state restore and baseline repeat controls. It is observational,
not another input family. Keep bulk output and movies ignored in the local
experiment directory; retain only compact evidence and selected complete FM2s.
Experiment branch: `codex/E032-goal-route-gains`. The definition was committed
as `b652b42`; the native run manifest records that clean source state.

## Results and conclusion

The254 entries export247 distinct movies (246 changed histories). No changed
policy is ahead at any measured prefix frame17590–17626. At17626 the best
changed case is `lr-rb-s17602-j17614`, trailing5.8125px with speed37 rather
than40. It is still airborne atY118; R000 is grounded atY176. None of the253
changed entries reaches the internal axe by17950 with inherited later inputs.
The explicit no-op and automatic baseline both reach17867. This is a bounded
continuation result; absence of the target is not a claim that every route died.

The steady grounded policy initially matches R000's integer steps through17594,
then falls behind. LR17590 followed by RB17591 yields raw speed2, exactly as
the airborne parent does; doubled friction alone does not guarantee a different
integer carry. At17601 it reaches speed11, whereas R000 did so at17599. The
best alternating policy gains some later acceleration back but does not recover
the prefix deficit. There is no positive position state to justify the reserved
repair budget, and no extra position writer in the proposed final-room policy.

Original-start pinned FCEUX independently replays the selected movie through
17626. The complete2048-byte branch RAM matches native; all37 subsequent frames
match all52 watched movement, camera, controller and timer fields. Instruction
hooks record the physics/animation/skid/friction/movement paths. This verifies
the diagnostic state, not a full-run completion. No new full finish check is
needed for a slower diagnostic with no native axe target.

Retained [grounded-best.fm2](candidates/grounded-best.fm2), SHA-256
`47ed8f02e8a84f56995415440009bcccc16339809a28bb06036203c30629ab47`,
is an unsuccessful diagnostic. [Screening](evidence/screening.csv),
[checkpoints](evidence/checkpoints.csv) and [summary](evidence/summary.json)
retain exact counts, hashes and the numerical limits. Bulk native, observer
and FCEUX output is local-only under `local/experiments/E035/`.

```sh
python3 experiments/E035-grounded-final-startup/observe.py --run local/experiments/E035/ground-001 --out local/experiments/E035/observe-ground-NEW
python3 experiments/E035-grounded-final-startup/verify.py --movie experiments/E035-grounded-final-startup/candidates/grounded-best.fm2 --out local/experiments/E035/fceux-ground-NEW --start 17589 --end 17626
python3 experiments/E035-grounded-final-startup/catalog.py
```

The catalog checks exact regenerated definitions and exported movie hashes,
native/observer terminal RAM, branch restoration, all watched FCEUX fields and
deterministic compact evidence. Read-only re-observations are counted separately
from changed input entries. This closes the specified grounded pulse family,
not all startup strategies. The first room's stepped entrance is distinct and
is tested separately in E034. No record has been promoted; R000 remains17868.
