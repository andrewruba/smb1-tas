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

## Startup result

All 646 changed movies reached the observation horizon. Twenty-eight first
reach speed40 on 2534, one update before R000. The best recorded lead uses
Left+Right, Right+B, then Left+Right on 2521–2523. It reaches
X88.0625/Y140 at raw speed40 on 2534 and remains 0.375 pixel ahead through
the first X256 and X400 crossings, with the original Y. These crossings
still occur on 2602 and 2659. No changed movie leads on 2690.

Pinned FCEUX reproduces the measured lead and the exact loss through 2690.
On 2671, immediately after landing at Y128, the lead is intact.
The grounded Left on 2672 subtracts 208 acceleration units. R000 has
force232 and stays at raw speed40. The new route has force128, drops to
speed39, and loses the lead during the neutral airborne stretch. On 2690
it trails by 0.8125 pixel. All 32 compared 2 KiB snapshots match native.

## Follow-up: keep running speed on the shelf and carry to the warp

Resume the exact earlier-running movie after 2664. `ImposeFriction`
updates fractional acceleration even while raw speed remains capped.
The player is airborne and facing right before the shelf landing. Each
added Right update at the running cap adds 228 to force modulo 256.
Five or six extra Right updates ending on 2670 predict force244 or 216
at the landing, enough for stock Left to keep raw speed40. A separate
repair uses Right+B on 2672 in place of Left to keep the ground running
cap, with a different facing for the next jump. Measure these effects
in native playback and verify a useful result in pinned FCEUX.

For each repair, continue the exact post-2690 controls from the R000
route, E177 low arc, E180 floor bypass, or E180 earlier exit support.
With the added 0.375 pixel, preserving E180's original 2.25-pixel lead
would put Mario more than one running update ahead of R000. That payoff
requires the modified inputs to pass the same enemies, gaps and shelves.
For each route compare a normal Down on 3766 with one on the conditional
earlier entry gate 3758. This gives 24 changed movies, an unchanged
parent and its restoration check through 4010, or at most 37,660 native
updates. Track shelf speed, the running return to X2050, early support at
the exit, wall crossing, and correct World 4 pipe and playable split.

```sh
python3 experiments/E184-one-two-entrance-acceleration/carry.py
python3 scripts/try_inputs_v2.py \
  --movie local/experiments/E184/startup-001/candidates/early-prep-424.fm2 \
  --config local/experiments/E184/carry.json \
  --out local/experiments/E184/carry-001
```
