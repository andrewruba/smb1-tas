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

## Result

The ordered collision calculation matches 21 ordinary updates across
the two original-start E320 FCEUX replays, their 7158 source latch in
the later destination, and 1,105 native westward corrections. The
576 archived tall-pipe inputs yield 27 pace-eligible observations
and eight distinct starting movement states. The five running starts
carry 129 camera pixels at Y112–128. Three other starts already hold
the camera after a stop at X1332–1332.0625 and Y142–150.

The bounded comparison completes **1,833,131** advances through all
three dry jump classes from these starts. It grants an independent
grounded launch, A hold or release, and relaxed horizontal motion
before and after the first contact. Each candidate keeps its dry
vertical recurrence, feet-before-sides order, speed reset and
camera timer. The source-pipe body and its shallow support are in
the loaded sample. The pace filter grants a free one-pixel east
correction on every future frame as an alternative to accelerating.

No running branch with sufficient forward pace and camera X1216 or
less reaches a camera-holding source collision. The top-support
comparison reaches **X1345.9375 at camera X1216**, 2.0625 pixels west
of the latch threshold. All surviving paths run out of allowable
camera movement by 7159. No new native history qualifies. This
covers the archive's frame-7148 roots with ordinary dry movement
and leaves different approaches to those roots open.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E351-four-two-fast-source-recovery/recovery.py \
  | diff -u experiments/E351-four-two-fast-source-recovery/evidence.json -
```
