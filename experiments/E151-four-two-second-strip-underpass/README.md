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

## Verified later clearance

The 936 changed input schedules produce 223 unchecked
rising entries, 558 stops and 156 running upper supports.
No unchanged recovery in this batch creates an inward
response. The [furthest low stop](candidates/rising-pass.fm2)
passes X850.9375/Y121 at raw 40 on 6938 and reaches
X853.4375/Y119 on the next update with no side contact.
The first nonnegative foot check stops Mario at
X857.4375/Y118 and camera 746 on 6941. The stop is half a
pixel east of E130's best camera-745 start but has one
more integer pixel of camera advance. Pinned original-start
FCEUX matches all 16 full game RAM observations.

## Recover from the later stops

For cameras 744, 745 and 746, keep the two most advanced
distinct position and force pairs for each observed facing
on the 6941 Y118 stop. Keep exact movie prefixes. Use
Left+B on 6942, then B alone until sustained Right+B on
6948–6951. Compare no early Right pulse, one Right+B
update on 6944–6949, and paired pulses on 6944/6947 or
6945/6948. Only include pulses before the sustained run.
On the lower ground use continuous Right+B or try a
three-, four-, or five-update simultaneous-direction
pulse beginning on 6961, or four updates on 6962.

Run the right- and left-facing batches separately, up to
960 changed schedules and one identical comparison per
batch. Score the last camera hold and live progress on
6982. A result needs at least 132 integer separation and
enough horizontal position to continue across the gap.
Measure actual arrival and finish separately.

```sh
for face in left right; do
  python3 experiments/E151-four-two-second-strip-underpass/recover.py "$face"
done
```

## Camera recovery result

The left-facing batch completes 960 histories from six
stops. The right-facing batch completes 640 from four.
The greatest integer separation is 131 for left-facing
and 127 for right-facing. The [closest hold](candidates/held-camera.fm2)
reaches X876.6875 at camera 745 and raw 24 on 6964. It
is 5/16 pixel short of the next separation. On 6965 the
camera resumes at 747 and separation stays 131. The
later approaches therefore supply no qualified gap or
source-pipe continuation.

Pinned FCEUX 2.8.0 matches all 21 overlapping full game
RAM samples from the original start. See the [compact
evidence](evidence.json) for the three batch manifests and
both selected replay observations.

```sh
cp experiments/E151-four-two-second-strip-underpass/candidates/held-camera.fm2 local/experiments/E151/held-camera.fm2
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E151/held-camera.fm2 \
  --out local/experiments/E151/fceux-held-camera-repeat --start 6941 --end 6982
```
