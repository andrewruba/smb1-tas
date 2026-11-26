# E027 — Push lift support into roof traversal, before execution

The42 boundary entries completed, bringing initial discovery to189 entries.
13 changed lift inputs keep Mario supported after his Y-high byte becomes0;
the representative first crosses above the screen at3667 and remains grounded
through3700. Support ends only when he becomes fully offscreen, then he falls
back and lands on the second lift. This is an observed controller state, not a
pure source hypothesis or a faster route. The long wait is part of its cost.

The source explanation corrects the provisional boundary prediction:
`CheckPlayerVertical` at `$DC41` compares offscreen bits with`$F0`; when the
Y-high byte differs from1, its early return leaves that comparison's carry
unchanged. A partially offscreen player can therefore return carry clear and
pass the caller's BCS rejection despite Y-high0. Read-only FCEUX hooks at the
entry and`ExCPV $DC51` are requested to confirm this instruction path. The later
full-offscreen carry rejects support. This says nothing about arbitrary pages.

The next question is whether the above-screen grounded state, or earlier high
lift positions, provides a real route above the exit obstruction. Testing only
the most expensive top boundary would miss cheaper departures near roof height.

## Exact97-entry continuation family

Parent [lift-brake28-lb.fm2](candidates/lift-brake28-lb.fm2), SHA256
`0e8f567b0827da2d1a2ab563576c5eff4cf018c96da1c1fd03781e806ae0da2d`.
Its longer brake puts Mario farther left on the same ascending lift, leaving
more space for horizontal acceleration. The complete parent is an original-start
R000 derivative with Left+B3492–3519 and neutral afterward through3740.

Branch after3519; common horizon3820. One inherited no-op plus96 variants:

- Begin a Right+B approach at3520,3540,3598,3615,3632,3649,3667 or3683.
  Neutral from3520 until the selected start. Later dates sample support near
  Y48,32,16 and above-screen0/−16; exact height and accepted jump are observed.
- Lead with RB for0,12,24 or28 frames, then hold R+B+A for8,24 or40 frames.
- Release only A and continue RB to3820. No other buttons. Earlier prefix,
  reset/controller2 and all rows after3820 remain inherited.

`traverse_generate.py` validates97 distinct full movie histories in
`roof-traverse.json`. These97 consume part of the conditional512-entry followup
allocation; total episode entries become286 if all execute. No further family
is implicit. The full-RAM observer and earlier recorded scripts remain unchanged.

## Score and stop honestly

Require real fresh jump acceptance or a demonstrably useful supported departure.
Track signed world Y (`256*(Yhigh−1)+Y`), collision state/timer and actual head/
foot/platform contacts. Record first traversal past the exit obstruction at
worldX2688, whether passage was above its roof, subsequent safe floor/roof landing,
warp control and camera activation. Compare absolute frame counts and all prior
waiting to R000, not only distance after takeoff. Cross-area X is not a score.

A route above the obstruction is a useful capability even if later. It earns
further repair only with a concrete timing/state use; an early screen crossing
without safe recovery or correct warp activation does not establish a gain.
The end3820 horizon does not measure playable4-1 or full completion. Any record
claim still needs a repaired full movie and original-start calibrated FCEUX timing.

After root review, commit and GO:

```sh
python3 experiments/E027-object-discovery/traverse_generate.py
python3 experiments/E027-object-discovery/traverse_run.py roof-traverse --out local/experiments/E027/roof-traverse-001
```
