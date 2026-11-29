# E323 · Bound the early two-nudge 4-2 shelf

The ordinary earlier-source screen is X564.125 with raw speed 40
and 132 integer pixels between Mario and the camera on 6843. The
actual timing objective is the correct 47/0 source latch by 7160,
followed by playable 8-1 before R000's 7933. This source-only
comparison measures distance to the approach screen. [Scoring](../../docs/FRAME_RULES.md)

## Measured control and scope

Use E318's original-start [early wall jump](../E318-four-two-early-charged-wall-jump/candidates/early-wall-jump.fm2)
and saved native and pinned FCEUX observations. Check the hashes,
both +1 horizontal corrections on 6797 and 6798, their camera timer
and side probes, and the 6813 grounded Y112 support at X493.3125,
raw and cached speed 24, force 124 and camera X361. Verify the
stock Small Mario routine and model against the saved post-shelf
updates, plus E200's archived E122 control. [E318](../E318-four-two-early-charged-wall-jump/README.md)
· [Game routines](../../docs/GAME_CODE.md)

The setup is the E314 fixed fresh 6773 jump with eleven A updates
and its 6789 side of the first descending foot contact. Retain the
same 6790 second-foot turn, six inward corrections through the
6796 floor, one-update fresh A on 6797 and a second zero-speed
correction on 6798. Require left-facing, leftward movement at raw
zero before the first effective Right on 6799. Right+B then runs
through the 6813 landing. The corner is dry and open for ordinary
walking-cap acceleration after the final correction.
[E314](../E314-four-two-phased-corner-prep/README.md)

## Bounded calculation

1. Grant E314's best first-foot X473.6875 with a raw −1 second-foot
   step. The first correction subtracts one pixel, the second adds
   15/16 net, and the next six add one pixel each. Those grants put
   the 6796 floor at at most X479.625. The two launch corrections
   take it to X481.625. Allow each four-aligned force from 208
   through 252 after charging on one of those corrections. The
   first Right adds 208 and later airborne Right adds 416 with the
   walking cap 24. Calculate the farthest shelf position in exact
   sixteenths and record the resulting force range.
2. Put every four-aligned force byte at the farthest 6813 shelf
   position. Keep raw and cached speed 24, facing left, motion
   right, active running-speed flag and running timer zero. This
   grants the greatest X to every phase, including phases skipped
   by the fixed approach. Reuse E200's checked ordinary movement
   model through 6843, with free choices of ground or air. Limit
   each phase to 100,000 transitions and all comparisons combined
   to three million. Keep one row per phase. Because the recurrence
   adds displacement to the starting X without further terrain
   checks, subtract its greatest travel from X564.125 to obtain an
   exact minimum starting X for the favorable movement model.
   Report the minimum for both the unrestricted force set and the
   narrower forces produced by immediate Right+B.
   [E200 calculation](../E200-four-two-clip-jump-edge/README.md)

The grant applies to the fixed two-nudge order, shelf date, speed,
facing and moving direction above. A different foothold date, jump
height, collision response or running state would supply a
different start to the calculation. Camera separation after the
shelf and pipe entry remain gameplay checks. Use existing files
and stock source only. The comparison has zero new emulator
inputs. Keep the deterministic report alongside the script.

## Results

See [results.csv](results.csv) after the source comparison.
