# E351 · Resolve source-pipe collision recovery from the fast 4-2 release

The E311 correct source entry on 7161 takes the World 8 pipe on
7711 and begins playable 8-1 on 7933. For the same transfer, the
one-update earlier boundary needs source entry by 7160 and World 8
pipe by 7710. The sought route must hold destination 47/0 through
source descent, reach playable 8-1 by 7912, and earn a calibrated
original-start displayed axe check if it advances that split.

## Starting state and hypothesis

Baseline record R000. Use the three E320 fast-release tall-pipe
archives from their original-start E195 setup at frame 6974. They
carry X1110.5625 at running speed and camera X981 on frame 7059.
Verify their pinned controls, checked input files, RAM hashes and
source terrain. E222 excludes ordinary westward stops on and after
7153 for the slower E218 approach. E320 grants arbitrary inward
corrections to screen an earlier stop on the faster approach, and
tests three selected 7148 roots. An exact collision sequence could
hold the camera with enough pace to reach the lip on 7160.

## Bounded comparison

Read `ScrollHandler`, `DoFootCheck`, `DoPlayerSideCheck`,
`ImpedePlayerMove`, and `HandlePipeEntry` in the verified PRG0
source. Verify the loaded source tiles and the normal west-side
stop and top support on archived native and pinned histories. First
relax the floor and airborne input choice after a camera-holding
collision but apply the actual probe order and actual corrections.
Allow every player Y within the source contact corridor unless a
vertical bound is demonstrated. Track X in sixteenths, retain raw
speed and moving direction, and allow up to two raw speed units per
update with an immediate cap reduction or skid-to-zero. Check a
first westward or eastward stop in the reachable source face from
7148 to 7159, with camera still at most X1216, and compare against
X1348 on 7160. Use the inherited frame 7148 archive roots with the
real camera and hold timer to check when a stop is still available.
Report any branches dropped at two million modeled advances.

If a modeled class permits the mouth, retain at most four distinct
E320 near-pipe controller origins relevant to that class. Try up to
512 total native approaches that vary the fresh A date and hold
from 7149–7159, with a separate short Left+B or Left+Right+B brake
and a choice of exit direction. Require actual 47/0 and camera at
most X1216 through the descent. Use at most 75,000 native advances
for the proposed roots, preserving both ports and all original
commands. Pin any new useful change from the original start in
pinned FCEUX. Keep bulk output under ignored local/experiments/E351/.
