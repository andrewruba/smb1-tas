# E026 — Collision-order discovery across two underground contacts

## Defined before input trials

Parent record R000, original movie
`movies/reference/happylee-smb-warps-1715M.fm2`, SHA256
`66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b`.
The user authorized another discovery pass across mechanics and slowdown spots.
This arm changes collision geometry and jump cadence at two sites, preserving
temporarily slower states and observed unusual behavior for bounded followup.

Initial allowance is at most192 explicit entries. This definition uses164:
73 coin/contact entries and91 exit-clip entries, including one inherited control
in each. Up to512 followup entries require an observed surviving mechanism and
a separately written, root-reviewed finite family before execution. Unchanged
observations and automatic restoration controls are counted separately.
There is no adaptive beam or gameplay RAM/ROM/register editing.

Read the required project workflow, scoring, setup, code/acceleration and E006
hypotheses, plus E008/E011/E012/E017/E019/E025 results before defining these
families. `generate.py` validates all masks using the unchanged shared harness,
pins every output FM2 hash in `plan.json`, and checks exact regeneration by default.

## A: Move the preceding 4-2 ceiling hop

E025's short jumps all contacted the wall at6785 before collecting the corner
coin. Its earliest fresh jump was6770 because the fixed prior hop landed6769.
The closest trajectory was only three pixels above the foot-coin threshold.
This family changes that earlier hop instead of repeating E025's fixed prefix.

Branch after6764; horizon6843. The independently observed R000 seed is world3,
level1, engine8, grounded, X417.5625/Y176, speed40, force32, facing2, camera305.
The live coin is at world X464/Y192, beside the brick column atX480. The prior
head bump sets positive Y speed and lands four frames after launch. The existing
6766 hop and its later6769 landing are not retained as requirements.

Use73 entries: inherited no-op, then eight prior/main-jump pairs × holds1/2/4 ×
three horizontal preparations. Pairs are: omit prior hop with main jump6767–6771;
or prior hop6765 with main jump6769–6771. Clear A only during6765–6774, insert the
selected one-frame prior pulse if present, and the chosen main A hold. Preserve
all other bits except the defined preparation:

- `inherit`: preserve original non-A bits.
- `rb`: RB from6765 through main-jump−1.
- `lrb`: the same RB preparation, but LRB on main-jump−1.

Apply A after preparation, so overlapping prior-hop A is preserved. Resume the
original inputs from6775. Original reset, controller2 and all unrelated rows stay
intact. This includes grounded speed/facing controls; successful early launch,
coin timing and later survival remain emulator questions.

Source facts: `PlayerBGCollision` checks head, then left/right foot, then sides
(`prg.asm:11149–11281`). Head/foot coin handling jumps to `HandleCoinMetatile`
(11339–11342) and omits subsequent checks for that collection frame. The effect
lasts one collection, not a persistent collision-disable flag. Small-player
feet sample Y+32 and side probes Y+24 (`12295–12308`). A skipped collision is
useful only if speed/displacement or a new contact state survives afterwards.

Score first coin disappearance versus first side-timer reset; signed speed,
position/subpixel, Y/vertical phase, grounding, facing/moving direction, collision
bits, repeated ejections and camera separation. Preserve actual odd trajectories
even if the original later inputs fail. At6843 compare R000 X534.625/camera402 and
E017 X558.9375/camera426, both speed40. A local contact improvement is not yet a
route gain: eventual targets remain valid wrong-warp readiness before7238 and
correct playable8-1 before7933, including setup and downstream interval phase.

## B: Alter head-bonk and walljump cadence in 1-2

E011 changed the earlier3509 jump and shifted the two late3579/3583 pulses
together. E017 changed force preparation and post-clip recovery. This family
instead changes the3560 second walljump and supplies a new repeated fresh-A
cadence through the interior clip, while preserving the horizontal approach.

Branch after3559; horizon3635. The independently observed R000 seed is world0,
level1, engine8, grounded atX2647.4375/Y96, speed40, force76, facing2, camera2533.
Baseline side contact3571 zeroes speed; it then creates grounded states at3578
and3582. Their next fresh jumps hit the ceiling, resume descending, and repeatedly
alternate one-pixel forward ejection with landing-associated backward correction.

Use91 entries: inherited no-op plus starts3560/3561/3562 × holds1/2/3/4/6 ×
fresh-A periods2/3/4 × phases0/1. Clear inherited A during3560–3589, insert the
chosen second jump, then one-frame A pulses starting3574+phase and repeating
every selected period through3589. Other controller bits are preserved exactly;
resume the entire original suffix from3590. Pulses that arrive airborne are
valid negative controls, not assumed jumps. No A holds overlap this later train.

Source facts: fresh A starts a land jump only when the pre-movement state is
grounded (`4910–4933`). Head collision can terminate upward motion before foot
checks. Descending foot contact with low Y nibble below5 grounds Mario; larger
nibbles call `ImpedePlayerMove` using moving direction (`11180–11233`). That
routine can clear speed, retain subpixel/force, and eject by one pixel
(`11547–11589`). The proposed cadence may alter which branch follows the next
head bump or omit a backward correction; this is a hypothesis, not a known gain.

Observe grounded frames, fresh-jump acceptance, signed speed, head-bump-like
vertical reversals, ±1 corrections, position changes larger than ordinary motion,
collision timers/bits and camera separation. Screen time to regain the far side
and speed40 plus the3635 exit state. Preserve unexplained viable states even if
slower. Correct4-1 readiness before3981 is the later timing objective; pipe contact
or changed X alone is insufficient. Full finish is the calibrated17868 reference.

## Execution and evidence

Root commits this exact plan/configuration before releasing input trials.
Pinned nesl and verified PRG0 ROM are unchanged; hashes are recorded by the shared
harness. Complete emulator savestates are restored, while CPU RAM snapshots are
diagnostics only. The per-frame experiment observer extends E018's read-only
observer with coin, vertical-phase and collision watches that the bounded
harness's terminal-only report does not supply. It replays the exact completed
movies at their original horizons and verifies full baseline trace/RAM repeat.

```sh
python3 experiments/E026-collision-discovery/generate.py
python3 scripts/try_inputs.py --config experiments/E026-collision-discovery/configs/coin.json --out local/experiments/E026/coin-001 --timeout 180
python3 experiments/E026-collision-discovery/observe.py --run local/experiments/E026/coin-001 --out local/experiments/E026/coin-observed-001
python3 scripts/try_inputs.py --config experiments/E026-collision-discovery/configs/clip.json --out local/experiments/E026/clip-001 --timeout 180
python3 experiments/E026-collision-discovery/observe.py --run local/experiments/E026/clip-001 --out local/experiments/E026/clip-observed-001
```

Selected mechanisms require root-serialized original-start FCEUX replay.
Full dumps and images remain in ignored `local/experiments/E026/`; compact
findings, selected original-start FM2s and exact bounds are retained here.
No full-run timing, record promotion or global exclusion is claimed at definition.
