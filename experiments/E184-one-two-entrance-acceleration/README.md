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

Pinned FCEUX reproduces the [earlier running start](candidates/early-running-start.fm2)
and its subsequent loss through 2690.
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

### Carry result

All 24 repairs keep speed40 on the shelf and retain the 0.375-pixel lead
through 2690. Twelve routes combining the startup repair with E180 reach
grounded running X2050 on 3319, one update earlier than R000. The
six-update [startup and floor combination](candidates/startup-floor-composite.fm2)
grounds on 3546 at
X2618/Y128, raw speed40, force112 and camera X2504. R000 first grounds
at this height on 3548. At frame 3546 the new route leads by 2.5625
pixels and the camera leads by three. The unchanged wall variants remain
west of X2688. Pinned FCEUX reproduces the six-update composite through
4010 and matches all 119 compared native 2 KiB snapshots.

## Follow-up: match the stock wall approach one frame earlier

Resume the verified six-update composite at 3334. Four Right+B+A updates
on 3335, 3336, 3507 and 3508 run the airborne motion routine at raw speed40.
Removing Right from those updates preserves A and B, skips the addition
of 228 to force and is predicted to leave motion unchanged. The first
pair changes the force before the neutral one-unit loss on 3491, but
both force values still borrow against 208, and the next Right+B still
recovers raw speed40. The full four-update removal predicts force224
on the 3546 landing. Right+B on 3547 would then reach X2620.5/Y128, raw
speed40, camera X2506 and force196. R000 reaches X2620.4375 with that
height, speed, camera and force on 3548. The predicted entrance depends
on the composite's added speed and existing lift timing.

Compare removing both pairs, only the early pair, only the late pair, or
neither pair. All choices use Right+B on 3547. Replay the complete R000
wall inputs or E099's faster roof approach one frame earlier, from 3548
through 3645 or through the later return on 3766. Use independent Down on
3758, 3765 or 3766. This is 48 changed movies through 4010 with a parent
and its restoration check, at most 37,134 native updates. Score whether
the entrance actually matches, wall crossing and correct World 4 pipe
and playable 4-1. Verify a qualifying movie through the displayed finish.

```sh
python3 experiments/E184-one-two-entrance-acceleration/phase.py
python3 scripts/try_inputs_v2.py \
  --movie local/experiments/E184/carry-001/candidates/exit-r6-d3766.fm2 \
  --config local/experiments/E184/phase.json \
  --out local/experiments/E184/phase-001
```

## Wall phase result and verification

The four removals reproduce Y128, raw speed40, force196 and camera X2506
one update before R000, at X2620.3125 on 3547. The predicted X2620.5 is
0.1875 pixel farther east. The first pair of removals wraps the force
below the neutral braking threshold before the lift updates. Mario slows
to raw39 and raw38 on 3490 and 3491, and has recovered only to raw39 on
3492. Those three updates explain the loss relative to the prediction.

Twelve [shifted E099 approaches](candidates/shifted-wall-approach.fm2)
cross X2688 on 3591, three updates ahead of R000. Twelve shifted stock
approaches cross on 3594. The best retained early crossing is at
X2688.1875/Y64 with camera X2563. On 3758 its camera is X2770, 46 pixels
short of the warp-activation threshold X2816. No changed history reaches
warp control 4, the World 4 pipe, or playable 4-1 by 4010.

The three batches cover 718 distinct changed histories and 187,474 frame
updates with controls. Three original-start replays in pinned FCEUX 2.8.0
match all 206 compared 2 KiB snapshots. The last two replays run through
4010. The [evidence](evidence.json) records the trial counts, movement
checkpoints, and input, toolchain and trace hashes. To reproduce the
observations, use `experiments/E105-eight-four-nearer-fish/verify.py` with a
fresh `--out` directory, the movie and frames below, and
`QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy`.

| Movie under `candidates/` | `--start` | `--end` |
| --- | ---: | ---: |
| `early-running-start.fm2` | 2520 | 2690 |
| `startup-floor-composite.fm2` | 2664 | 4010 |
| `shifted-wall-approach.fm2` | 3334 | 4010 |
