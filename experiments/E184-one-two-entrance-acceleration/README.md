# E184 · Accelerate from the first 1-2 landing

## Starting state and hypothesis

R000 starts playable 1-2 on 2486 and falls to its first floor support. On
2520 Mario is at X62.3125/Y176, raw horizontal speed20 and acceleration
force200. The stock grounded sequence prepares facing with Left+Right and
Left, uses Right+B on 2525, and starts its first jump with Right+A on 2527.
Mario first reaches raw speed40 on 2535 at X90.1875.

The verified PRG0 game's `X_Physics` doubles friction when facing differs
from movement. A grounded direction can set the facing used on the next
update, and B can select the running limit when moving in the same
direction. `CheckForJumping` runs before horizontal physics. A launch with
cached speed at least 25 can keep the airborne running limit. The test
looks for a faster preparation or an earlier running jump that keeps the
first stretch of upper-block and Goomba inputs usable.

[E075](../E075-one-two-upper-lift/README.md),
[E087](../E087-one-two-early-seam-rebound/README.md), and
[E099](../E099-one-two-wall-contact-search/README.md) cover direct wall
approaches, earlier wall footholds and the route inside the roof. E180
loses its floor-route lead in the wall sequence. This entrance test uses
the original R000 route before those geometry changes.

## Bounds and score

Replay the exact R000 movie through the first floor support on 2520 in
the pinned native NES toolchain. Allow any of neutral, Right, Right+B,
Left, Left+Right or Left+Right+B on three consecutive updates. Use these
three families:

- Edit 2521–2523 and keep the original jump and late preparation.
- Edit 2524–2526 and keep the original early preparation and jump.
- Edit 2521–2523 and move the original rows 2525–2536 one update earlier
  across 2524–2535, including the jump.

The first two families omit their unchanged parent combination. There
are 646 changed controller histories through 2690, one automatic parent
episode and one restored check, for a maximum of 112,680 frame updates.
All controller rows after the selected changes are inherited from R000.

Measure first raw speed40, airborne entrance pose, and running passage
at X256 and X400. R000 crosses them on 2602 and 2659, at raw speed40. The
primary local comparison is same-frame X with usable motion through the
nearby enemies and blocks, especially on 2690, where R000 is at
X477.6875/Y68. A promising lead earns a separate bounded carry toward the
actual World 4 pipe and playable 4-1. R000 enters on 3766 and starts
play on 3981. Verify decisive local findings in original-start pinned
FCEUX and score any earlier split and calibrated finish separately.

```sh
python3 experiments/E184-one-two-entrance-acceleration/startup.py
python3 scripts/try_inputs_v2.py \
  --config local/experiments/E184/startup.json \
  --out local/experiments/E184/startup-001
```

Generated files and bulk observations are under ignored
`local/experiments/E184/`.

## Results

Gameplay pending.
