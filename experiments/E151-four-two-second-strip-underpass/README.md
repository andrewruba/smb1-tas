# E151 · Pass the second 4-2 brick face while still rising

The project best remains 17,868 displayed frames. The
current earliest correct source-pipe latch is 7161. A
correct 7160 latch could bring the World 8 pipe to 7710
and playable 8-1 to 7912. Measure both actual transitions
and the full finish for any qualifying route.

E130's strongest late approach reaches 131 pixels of camera
separation, a quarter pixel short of the next integer at the
end of the camera hold. Its 6925 jump family runs into the
right-side probe of the X864 brick strip on 6938 while still
rising near Y120–122. A multi-update brake early in that jump
can keep Mario west of X851 on 6938. If Y is below 120 on the
following update, his right-side sample at Y+24 passes above
the brick. His foot sample at Y+32 can overlap it, but a
negative vertical speed bypasses the foot response. This can
carry running speed deeper under the strip before the first
nonnegative foot check. The sign of the following motion
then controls whether the one-pixel response moves inward.

Start at 6921 from E130's verified `fast-descent.fm2`,
grounded at X810.5625/Y176 at raw 40. Take a fresh jump
on 6925 with 10–13 updates of A. Compare Right+B and
Left+B on 6924. Use a one- to five-update Left+B brake
beginning on 6925–6930. Resume Right+B immediately or on
6934, 6937 or 6939, using B alone between the brake and
recovery. Preserve the A window on each input and use
Right+B elsewhere. Merge identical schedules and run at
most 960 changed histories and one control through 6951.

Record the first early stop, actual unchecked rising entry,
first descending foot response, camera and position. An
unchecked entry with enough X earns an inward-foot and
camera-hold test. A useful lower-floor state needs at least
132 integer pixels of separation and X to reach the later
source approach. Bulk observations stay under ignored
`local/experiments/E151/`.

```sh
python3 experiments/E151-four-two-second-strip-underpass/underpass.py
```
