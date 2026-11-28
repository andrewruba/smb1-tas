# E130 · Carry downward speed off the upper shelf in 4-2

E128 reaches the source approach at X1339.6875 on 7152, ahead
of E122. At camera 1217 all 16 tested pipe entries load 66/8.
A source route needs its position lead with 132 integer pixels
of separation. The project record is R000 at 17,868 displayed
frames. Only the actual earlier 8-1 transition and an earlier
calibrated finish qualify.

## Starting state and hypothesis

Use the original-start [E128 lower-launch movie](../E128-four-two-clip-steering/candidates/lower-launch.fm2)
through 6888. A Goomba stomp followed by the air recovery gives
X728.0625/Y112, raw speed 40 and true ground on 6888. On the
ordinary run-off, Mario has X765.5625/Y112 and vertical speed zero
when the left foot leaves the shelf on 6903. Continuous Right
would hit X800 at Y132 on 6912. A five-update brake avoids the
brick, at a cost of horizontal progress. E128's best left-facing
lower launch reaches X814.4375/Y176 at raw 40 on 6923. Its
6924 jump makes six inward moves against the second strip, but the
following left-side probe reaches only X863 while Mario is falling.
An earlier or farther-right lower launch changes that contact.

The measured block buffer has the long shelf at Y144 and its
ceiling down through Y95, both ending at X767. The first
floating strip is at X800–831/Y144, with open space below.
`JumpSwimSub`, `PlayerBGCollision`, `SolidOrClimb` and
`DoFootCheck` allow a hop to contact the ceiling, then descend.
If its feet pass the shelf edge while falling, Mario can carry
downward velocity under the first strip. A jump too early lands
back on the shelf. A late jump may pass above the brick or fall
beside it. E128 explored the late jumps immediately before the
edge. This test starts in the earlier post-Goomba window.

## Fixed first screen

Keep Right+B on 6889–6930. Press fresh A on 6889–6897 and hold
it for 1–20 updates. For 6890–6897, also try replacing the
previous update with Left+B. Preserve controller 2 and reset
commands. The 340 hop histories, explicit Right+B run-off,
automatic parent and restoration control use at most 21,294
native advances.

Observe the ceiling hit, Y and vertical speed at the edge,
first side stop and first Y176 running ground. A qualifying
lower pose must make a useful earlier or faster approach to the
second strip, where continued inward correction and recovery
must be measured separately. Keep unselected movies and full
traces in ignored `local/experiments/E130/`.

```sh
python3 experiments/E130-four-two-shelf-descent/scout.py
```

## Earlier Goomba jump and descent

All 341 changed schedules in the first screen and the restored
control completed. The greatest falling Y on 6903 is 92 with
vertical speed 4. The run-off comparison and 136 jump variants
hit the west side of the first strip. No changed history reaches
Y176 ground with raw speed at least 39 by 6930. The first jump
in this screen starts too late to carry downward speed from a
height near the edge.

In the separate Goomba scout, a one-update A on 6850 avoids
the later landing delay and yields [ground on 6885](candidates/early-shelf-ground.fm2)
at X720.5625/Y112 and raw speed 40. Right+B fills the remaining
updates after 6843. The scout completes 554 changed histories
and one restoration check. Thirty-one histories tie the earliest
clean landing. Six earlier landing observations are immediately
followed by contact with a remaining Goomba under continuous
Right+B. The measured collision boxes still overlap on a modeled
fresh A update from those poses. From the clean 6885 floor, repeat the fixed
screen with fresh A on 6886–6890. Use 1–20 updates of A and,
when there is a preceding update in the window, optionally
use Left+B to face left. The 180 hop histories, the explicit
run-off, automatic parent and restoration control use at most
15,120 native advances. A candidate needs enough height and
downward speed by 6903 to miss the X800 side, with a useful
running pose by 6923.

```sh
python3 experiments/E130-four-two-shelf-descent/scout.py --early
```

## Lower approach and second-strip contact

The earlier descent screen has 21 changed running-floor arrivals.
The [fast descent](candidates/fast-descent.fm2) holds A on 6886–6890
and Right+B otherwise. On 6903 it is X765.5625/Y105 with
downward speed 4. It clears the X800 side before grounding at
X810.5625/Y176 with raw 40 on 6921. On 6923 it reaches X815.5625
at raw 40, 1.125 pixels ahead of the strongest E128 lower pose.
The E128 camera separation remains 112 on this lower segment.

Try a fresh jump from this exact original-start movie on
6922–6925 with A held 10–13 updates. Use Right+B, independently
vary zero to 16 B-only updates starting two updates after the
jump and optionally replace the direction on relative update
0, 2, 4, 6 or 8 with Left. When it fits, independently try
Left+B on the update before launch to face left. Preserve A
when replacing horizontal input. The four batches contain at
most 2,856 changed histories before removing duplicates.
Observe first side or foot stop and any top landing through
6951. A low, sufficiently deep contact qualifies for a
separately defined inward-correction recovery. The original
camera separation remains a measured outcome.

```sh
for launch in 6922 6923 6924 6925; do
  python3 experiments/E130-four-two-shelf-descent/edge.py "$launch"
done
```

## Running recovery after the earlier contact

All 2,744 changed second-strip histories completed, with four
restoration checks. The 6924 launch supplies a low 6940 stop
at Y118. Several left-facing poses reach X857 with camera 746.
Five distinct forces are available at X856.9375/camera 745.
These poses are east of E128's 6924 launch stop, so their left
probe can reach the strip after six inward foot moves.

Use the eleven pinned input prefixes in `recover.py` through the
6940 stop. They cover the highest X on each camera column and two
nearby positions. Use Left+B on 6941 to initiate the inward
correction. Try zero or one intervening Right+B update between
6942 and 6948, then restart continuous Right+B on 6946–6950.
Other intervening inputs hold B alone. On the lower floor test
the listed simultaneous-direction pulses around 6960. Observe
the last camera hold and the running approach through 6982.
The 1,705 changed histories run in two batches beneath the
harness's 1,000-trial limit. With controls they use at most
118,091 native updates. The initial single-batch submission
was rejected during configuration validation before emulation.
Use measured position and separation to decide whether a candidate
can carry the movement through the lift and later pipes.

```sh
for group in 0 1; do
  python3 experiments/E130-four-two-shelf-descent/recover.py "$group"
done
```

A separate line lands on top of the strip on 6939 from the
6922 launch. At X855.5625/Y112 it retains running speed and
112 camera pixels. It reaches upper support 14 updates before
E128's separated upper line. That leaves more position to
spend on a later contact if the high line crosses the gap.

The low recovery finishes all 1,705 changed histories and both
restoration checks. The greatest X at the last held-camera update
is 876.75 on 6963, camera 745. It remains a quarter pixel short
of separation 132. The [selected low route](candidates/earlier-thin-strip.fm2)
reaches X916.8125/Y178 on 6982 with raw 40, 2.0625 pixels ahead
of E128's lift approach at the same update. Separation is still
131. The last camera hold and remaining trail are independently
replayed in FCEUX.

The high line tests 225 strip departures. Holding Right+B+A on
6960–6963 lands on the far side on 7001 at X1010.5625/Y176 and
raw 40. The [selected high line](candidates/fast-far-floor.fm2)
reaches X1118.0625/Y176 at running speed on 7044, 8.75 pixels
ahead of the E042 body-contact starting position at that update.
This has 51.4375 pixels of position margin against the later
ordinary cap projection. Its camera separation is 112. The
archived E042 body recovery alone spent more than the available
margin, so a faster offset and exit still need an actual test.

Pinned FCEUX verifies the two descents, the faster low recovery
and the high far-floor route from the original start. None of
these replays measures the correct earlier pipe or a run-time
gain. The selected horizons and overlapping observations are in
[compact evidence](evidence.json).

```sh
python3 experiments/E130-four-two-shelf-descent/catalog.py
```

## X1152 pipe body on the fast line

Replay the fast far-floor movie through 7038. The frame-7040
ground is X1108.0625/Y176 with raw and cached speed 40,
force 68, camera 996 and destination 47/0. The loaded west
pipe is X1152–1183. Its top is Y160 and body is Y176–207.
`DoFootCheck` can stop a downward foot sample at Y133–135
if Mario clears the near side while rising or high enough.
Turning left on the first low contact can make the inward
correction go right. These contacts may reach a grounded
Y144 interior while `ScrollHandler` holds the camera.

E042 measured a safe Y144 interior and twenty inward steps,
but its exit cost 76.8125 pixels against its cap line by 7110.
The E130 line can spend at most 51.4375 pixels if it is to
reach the later positional threshold. The immediate question
is whether an earlier interior starts farther right or with
a more favorable camera and plant phase. The E042 contact-a
transferred four updates earlier predicts a first low stop
around 7055 and interior support around 7061. These are
predictions until verified in the emulator.

Try fresh A on 7042–7045 with one to three preceding Left+B
updates, holding A for four to six updates. Keep Right+B in
air or apply Left+B on the first or second A update. Give two
Left+B updates starting on 7054–7058, then B alone through
7068. Keep Right+B in the other frames. The 540 histories and
two controls have a ceiling of 23,298 native updates. Observe
the first foot stop and first Y144 body support before testing
an exit. Preserve controller 2 and all reset commands.

```sh
python3 experiments/E130-four-two-shelf-descent/pipe_contact.py
```

The first test completes 540 changed histories and a restored
control. It records 94 low stops and 61 Y144 supports. The
furthest support reaches X1148.375 on 7061. The previous
update at X1149.375 is 0.625 pixel short of X1150, where the
left probe at X+2 would find the pipe. On 7061 the right
probe instead sends Mario back to the west. None keeps the
left-side contact needed for continued inward movement.

## Deeper foot contact

Shift the first jump to 7044, holding A for five updates.
That arc reaches Y137 at 7053. A continuous cap line is
already too far east and hits the side. The useful band is
up to X1138.9375 on 7053, followed by running-speed updates
to the first downward foot contact. The one-update shift
permits position to be spent earlier in the jump to reach
the band with higher speed. The side check below Y136 and
the foot probes at X+3 and X+12 are the measured gates.

Use the same 7038 movie. Try one to three previous Left+B
updates, then a Left+B interval of two to six updates
beginning on any of the first four jump updates. Add zero
or one B-only update on 7050–7053. Resume Right+B, then
switch to two Left+B updates beginning on 7056–7058 and
B alone through 7068. Preserve the A schedule. This bounds
the test to 900 changed histories before deduplication and
a restored comparison. Require Y144 with the left-side
collision mask and continued inward movement to select a
shorter release from the pipe body.

```sh
python3 experiments/E130-four-two-shelf-descent/pipe_depth.py
```

The retimed test completes 846 changed histories and a restored
control. It observes 620 low stops and 42 interior supports.
The [selected route](candidates/near-pipe-interior.fm2) reaches
X1151.375/Y144 at raw speed zero on 7062, camera 1034, with
collision mask 253 and side timer 16. This is three updates
earlier and 0.125 pixel farther east than E042's body support.
The near-pipe Piranha at X1160 is still present. The stock route
allocates it on 6962, before the X1024 vine can be reached.

## Exit from the near pipe

Use the exact 7062 interior movie. One family jumps on
7063–7071 from the west side of the Piranha's horizontal span.
Use B alone before jumping, with an optional preceding Right+B
or Left+Right+B. Hold A for 1, 4, 8, 12, 16, 20 or 26 updates.
Delay Right for zero, one, three or five updates after takeoff.
The question is whether Mario can rise above the plant before
his horizontal box reaches it, then land above the body with
enough position and camera separation.

The other family takes the first inward steps below the plant.
Start continuous Right+B on each odd update from 7063 through
7077, optionally replace the first running update with
Left+Right+B, or use four Left+Right+B inputs starting eleven
updates after the run starts. Test no jump and jumps delayed
6, 10, 14, 18, 22 or 26 updates, with 6, 12, 18, 24 or 30 A
updates truncated at the horizon. Starting the run earlier may
trade some separation for retained speed, while a later jump
could use that speed to clear the plant and reach the raised
blocks at X1216.

The two batches have at most 1,500 explicit schedules in total,
before removing duplicates, with one restored comparison each.
Observe plant clearance, actual support and separation on 7110.
The optimistic position threshold is X1231.625 at this point,
even granting cap through 7152. A competitive pose also needs a
usable height, speed and camera separation for the next pipes.

```sh
for kind in above running; do
  python3 experiments/E130-four-two-shelf-descent/pipe_exit.py "$kind"
done
```

The two batches complete 1,324 changed histories and both
restoration checks. All 700 early-jump inputs lose Mario at
the Piranha. The running family preserves 20 live exits.
The [fastest exit](candidates/fast-pipe-run.fm2) runs below
the plant without a further jump. Pinned FCEUX confirms
X1172.3125/Y144 with raw 23 on 7089 and X1215.6875/Y176 with
raw 40 on 7110. It gains 18.1875 pixels over the E042 exit
but falls 15.9375 pixels short of the projected position
threshold, with 125 pixels of separation. The biggest retained
separation is 127 at X1212.6875 on 7110. Neither exit is aligned
for a source-pipe timing test.

## Earlier camera hold at the stacked X800 bricks

The first floating strip also has a row at Y80 above its Y144
landing. From the earlier shelf movie, retain the full running
position while preparing to face left. The observed 6898 jump
with eleven A updates stops at X792.0625/Y54 on 6914. Left+B
on 6915 starts six eastward foot corrections. They reach X798
at Y63, and the left side then pushes east on both 6921 and
6922. At the second row, Mario lands at X806.5/Y112 on 6933.
Four simultaneous-direction inputs raise the running speed
before scrolling resumes. Camera 681 and X811.875 on 6937
give separation 130. Eleven changed contact inputs and a
restored comparison measure the two distinct solid rows.

The [upper-strip transfer](candidates/upper-strip-transfer.fm2)
keeps that separation through a running hop on 6944. A second
25-history native screen verifies the departure choices, and
pinned FCEUX confirms the chosen upper landing on 6964 and
X916.9375/Y113 with raw 40 and separation 130 on 6982. That X
has 5.3125 pixels of margin against the optimistic 7152 cap
projection. The continuous run-off gains 135 separation at
6982 but is 49.125 pixels behind the running hop at speed 21.

One later low contact shifts the jump to 6899. At Y57 on 6912
it must stay west of integer X787, then run to the downward
foot check on 6915. The source schedule uses Left twice, two
neutral updates, Right once, neutral once, then Right, all
with B. Test zero to four extra neutral updates from 6905,
zero to three capped neutral updates from 6913, a rightward
preload on 6922–6924, and zero or two to five simultaneous
direction updates from 6935. Take a one-update running hop
from the first strip on 6944–6946. The 900 changed controller
histories and controls use at most 84,468 native advances
from the 6896 state. Observe the contact and running separation
through 6982. This tests a slightly deeper stop and its later
release without adding a new horizontal reset.

```sh
python3 experiments/E130-four-two-shelf-descent/upper_contact.py
```

All 900 changed histories and the restoration check complete.
The later jump stops at X793.4375/Y54 on 6915 and obtains
lower-strip support on 6934. The nearest final hold reaches
X812.625 with camera 681 on 6938, three eighths of a pixel
below the next integer camera separation. The [selected
running transfer](candidates/later-upper-transfer.fm2) reaches
X915.6875/Y112 with raw 40 and separation 131 on 6982. At
that checkpoint it projects 4.0625 pixels beyond the forward
threshold at immediate cap, with one camera pixel still missing.
Pinned FCEUX confirms the selected movie from power-on.

The measured new contacts improve local position or camera
separation. They supply no correctly timed earlier source pipe,
earlier 8-1 or faster displayed finish. The record remains
R000 at 17,868 displayed frames. All selected replays and
diagnostics are recorded in [compact evidence](evidence.json).
