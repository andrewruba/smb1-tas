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

## Results

Gameplay pending.
