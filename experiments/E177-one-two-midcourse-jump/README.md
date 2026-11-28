# E177 · Preserve running speed through the middle of 1-2

## Starting state and hypothesis

Parent R000, 17,868 displayed frames. The original-start prefix ends after
frame 2954 at X1137.6875, Y176, horizontal speed40 and force184. R000 faces
backward on the ground before a Left+A takeoff at 2963. It then coasts at
speed38 through frame 2980 and reaches speed40 again on 2981. Uninterrupted
speed40 would cover 2.25 more pixels by then. The existing movie reaches
the next playable section, 4-1, on 3981.

`CheckForJumping` in the byte-identical NES game code chooses the vertical
jump profile using cached speed. `X_Physics` separately chooses the horizontal
cap and faster friction when facing differs from motion. A fresh A with
different horizontal steering may retain the high-speed jump and reach the
same next series of upper-block jumps at speed40. The existing route lands
at Y112 in time for its next A press on 3003. The existing R000 replay runs
at speed40 from 2981 to 3548. A lead that survives the block jumps could
reach the warp approach with a different contact phase. E017 varies the
fractional setup near frame 3548, and E075 reroutes through the final lifts.
This experiment changes the earlier jump using ordinary NES controller
inputs throughout movie playback.

## Bounds and score

Use the pinned R000 movie, PRG0 ROM and native nesl harness from the
[toolchain](../../docs/SETUP.md). Try a fresh A on 2955–2969 with a hold
of 1, 4, 8, 12, 14, 16, 17, 18, 20, 24 or 32 frames. Try four steering
histories. Coast through the jump, run right throughout, prepare with one Left
and then jump Left before coasting, or use the same Left setup and accelerate
right immediately after takeoff. Changes end on 3002. All 660 changed
histories inherit the original rows from the next A press on 3003 and are
measured through 3150. The upper bound is 132,706 native frame updates
including original-prefix and baseline restoration checks.

Track X, Y, horizontal speed, acceleration force, camera and the active game
routine through the next block jumps. For a leading history that fails the
stock suffix, keep distinct states ranked by running progress and grounded
support. Use a separate documented finite continuation and compare first
playable 4-1 to 3981. A warp entry as early as 3758 is the prior measured
loading-phase target, eight frames earlier than R000's entry. Confirm selected
findings from the original start in pinned FCEUX. A local lead and an earlier
warp entry are intermediate measurements.

```sh
python3 experiments/E177-one-two-midcourse-jump/search.py
python3 scripts/try_inputs_v2.py --config local/experiments/E177/screen.json \
  --out local/experiments/E177/screen-001
```

Generated configs, exhaustive observations and unselected movies are under
ignored `local/experiments/E177/`.

## First screen

The native screen completed 660 distinct changed controller histories, the
R000 control and its restoration replay. The unchanged launch with A alone
and a 17-update hold reaches X1207.6875/Y106 at speed40 on 2982. R000 is
2.25 pixels behind at the same height. The new route touches the third
Goomba on 2983 with vertical speed −1 and enters the small Mario death
routine. R000 passes that frame and stomps the Goomba on 2985, producing
the extra height for the jump from the next shelf.

The low route with Right+B+A on 2960 keeps the 2.25-pixel lead through
3036, but it passes below that Goomba and has fallen to Y160 on 3036,
against Y70 in R000. It loses running speed before 3100. All 660 changed
histories trail at the 3150 horizon. These are native observations.

## Follow-up: keep the launch and retime the Goomba contact

`PlayerEnemyCollision` evaluates alternating updates. Its ordinary Goomba
stomp check needs positive vertical speed unless the stomp timer is already
nonzero. Moving into the Goomba a collision update earlier while still
rising gives the measured failure on 2983. Smaller X gains might preserve
the 2985 stomp. Shortening the A hold could move the apex far enough back
to stomp on the earlier collision update. Either case has to preserve the
next shelf landings and the warp return to matter for section timing.

Start from the exact R000 input history through the original Left+A launch
on 2963. Independently release A on each frame from 2974 through 2982.
Add either no Right pulse, one Right update on 2964–2980, or two consecutive
Right updates beginning on 2964–2979. Retain all other controls, including
the Right input on 2981, and inherit all original rows from 2983 onward.
This gives 305 changed movies and the automatic R000 control. The native
budget through 4010 is 324,392 updates including the shared prefix and
restored control. Follow the Goomba's state and Mario's X/Y through the
contact and subsequent block jumps, then record World 4 pipe entry and
first playable 4-1. The section target uses the measured R000 world,
level, playable mode and engine, area 194, and entrance page 6.

```sh
python3 experiments/E177-one-two-midcourse-jump/contact.py
python3 scripts/try_inputs_v2.py --config local/experiments/E177/contact.json \
  --out local/experiments/E177/contact-001
```

Verify selected lead and failure movies from the original start in pinned
FCEUX. A tied or earlier playable section earns a comparison of the
calibrated displayed finish if the inherited route completes.
