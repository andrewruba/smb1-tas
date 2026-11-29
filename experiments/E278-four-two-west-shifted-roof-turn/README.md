# E278 · Shift the starting position of the 4-2 warp-roof turn

E122 enters the World 8 pipe on 7711 and starts playable 8-1 on 7933.
Target the actual pipe on 7710 and the earlier playable boundary at
7912. An earlier split needs a full original-start replay through the
calibrated displayed axe. The current benchmark is 17,868 frames.

## Starting state and hypothesis

Use E122's original-start `world-eight-7711.fm2` through 7596. Pinned
FCEUX records X882.0625/Y32, raw and cached speed 40, force 72,
camera X770, warp control 6 and scroll lock 1. The unchanged approach
has X942.0625 on 7620. E271 varies all 76 measured phase preparations
at that same X and excludes a qualifying no-jump return in its bounds.
Moving slightly less east before the brake can change the subpixel at
which the foot leaves the corner. It may reduce the subsequent westward
return distance or change the collision sequence. It can also delay the
release and cost more time than it saves. By branching after the lock,
the small adjustment leaves the earlier warp activation intact.

`OnGroundStateSub` calls `ImposeFriction` before horizontal movement.
B alone can lower a rightward runner's raw speed depending on the
stored force. The next Right+B updates can restore speed 40 while
preserving the accumulated position loss. The roof ends at X960 and
the last left-foot support has integer Mario X956. A subpixel loss
can therefore move a near-edge release across an integer boundary.
Use the actual game for the departure and all later probes.

## Fixed controller comparison

Through 7620 compare the original input with 42 short coasts. Starting
on any update 7597–7610, hold B alone for one, two or three updates.
Use Right+B on the other updates through 7620. From 7621 test the exact
E122 continuation and the twelve E132 brake/coast turns, followed by
Left alone through 7662 for the E132 turns. All trials keep A released
through their roof release and preserve controller 2, movie commands,
and the rest of each movie. Deduplicate identical histories and include
the unchanged and restored controls. Use the V2 harness with at most
558 changed trials and 44,556 emulator updates including controls.

Log every update through 7662. Compare actual X/force at the last
setup update, first departure, side clearance, and right-pipe landing.
Use the E131 relaxed return allowance of two extra raw leftward units
per update, capped at 40. A right-pipe support projecting X812.9375 or
farther west on 7710 earns an actual Down continuation. Replay the
strongest distinct support from power-on in pinned FCEUX. Keep full
trial traces and unselected movies in ignored `local/experiments/E278/`.

## Verified result

All 558 changed histories and the restoration control complete. The
unchanged route matches all 67 archived E122 full-RAM observations.
Thirty-eight coasts preserve running speed through 7620 while shifting
Mario west by 1/16 to 9/16 pixel across eight distinct offsets. They
produce 494 shifted histories across the thirteen turns. Of those,
415 leave the roof at Y32 and land on the right pipe by 7662.

The [closest shifted route](candidates/closest-shifted-support.fm2)
uses B alone on 7600–7601. On 7620 it has X942 instead of X942.0625,
with the camera still at X770. It leaves the roof on 7631 at X957
and reaches Y128 support on 7659 at X937.875 with raw speed −24.
Its relaxed return reaches X813.875 on 7710, **15/16 pixel east** of
the mouth. E122's support projects to X813.75 under the same allowance.
Pinned original-start FCEUX matches all 2,048 bytes on all 67 selected
updates. No shifted route reaches the earlier mouth bound.

The first setup command stopped at the V2 preflight because a diagnostic
milestone was missing. Adding the right-pipe support milestone let the
same input set and horizon run. [Compact evidence](evidence.json)
retains the timings, offsets and hashes.

```sh
python3 -B experiments/E278-four-two-west-shifted-roof-turn/turn.py run
QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E278/native-001/candidates/b7600-2-d7631-1.fm2 \
  --out local/experiments/E278/fceux-selected-001 --start 7596 --end 7662
python3 -B experiments/E278-four-two-west-shifted-roof-turn/turn.py report \
  | diff -u experiments/E278-four-two-west-shifted-roof-turn/evidence.json -
```
