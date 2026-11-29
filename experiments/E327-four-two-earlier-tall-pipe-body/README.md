# E327 · Reach the 4-2 tall-pipe body from the earlier ledge

E311 enters the correct source pipe on 7161 and the World 8 pipe
on 7711. The earlier targets are correct source entry by 7160
and World 8 entry by 7710. Compare the actual playable 8-1
split against 7933 before timing a full run. The ordinary
source approach needs at least X1336.625 with 132 integer
camera pixels on 7152 and destination 47/0.
[E311 timing](../E311-four-two-native-remake-start/README.md)

## Starting movie and predicted contact

Use the independently pinned E326
[earlier ledge](../E326-four-two-early-near-pipe-rebound/candidates/earlier-ledge.fm2)
through 7079. Its SHA-256 is
`e091d95f3a1f901aa9aedf1c96b8346ee1977656f43cca385c4797822516ac0e`.
Match the complete saved RAM in the E326 original-start pin
`local/experiments/E326/fceux-earlier-ledge-001`. The root
is X1205.5625/Y112, raw and cached speed 40, force zero, camera
X1093 and facing/moving right. E086 started on 7082 at
X1204.3125 and verified Y80 body support on 7104, then ten
consecutive rightward nudges. Its tested exit reached only
X1330.5625 on 7159 at best while preserving the intended
destination. [E086 body contact and exit](../E086-four-two-tall-pipe-offset/README.md)

Right+B on 7080 and Left+B on 7081 predict X1210.5625, raw
40, force 20 and left facing. Start A on 7082 with Left+B,
then hold B+A without directions on 7083–7086 and Right+B on
7087. This predicts X1234.9375/Y73 on 7091, while the side
probe is still west of the pipe. Three more updates at cap
reach pre-foot X1242.4375/Y70 on 7094. Omitting Right on six
of the seven capped updates on 7088–7094 predicts first-foot
force 220 at the same position. Left+B on 7095 would move
at raw −1 before the eastward correction. A neutral fall
then predicts X1247.375/Y80, force 20 and camera X1130 on
7100. A one-update later turn gives a western comparator close
to E086's earlier-launch side of the same pipe.
[Movement and probes](../../docs/ACCELERATION.md)

The pinned E326 root has an extended Piranha at X1256/Y72,
slot 1. Its saved timer is 22 on 7090. At Y80 Mario can stay
below the plant's box, which ends at Y92 while extended.
A jump's second rising update can reach Y72 and touch that
bound. At this root, odd movie updates have an even game
counter and check enemy collisions. The planned release
tests the actual plant boxes, timing and live pose before
carrying any source attempt.

## Bounded native comparison

1. Compare all eight cap-preserving coast counts on 7088–7094,
   starting at 7088, with the same five-update jump and Left+B
   turn on 7095 or 7096. Keep the other post-turn input neutral
   through 7102. Include unchanged direct and restored E326
   controls. This gives 16 changed histories. Check the actual
   cached speed, first foot and correction, second foot, camera,
   side timer, Y80 support, plant boxes and correct destination.
   Allow at most 8,000 native advances.
2. Keep up to three distinct live Y80 supports through 7102 at
   camera X1130 or farther west. Prefer an east-side force of
   0–47, the fastest farthest-east support and one west-side
   comparison. For the east supports, choose a fresh jump
   immediately or after one or two neutral nudges. Try B+A or
   Right+B+A, hold A for one or three updates, and use B-only
   or Right+B on the second airborne update. Use Right+B
   afterward. For the west support also compare fresh B+A after
   zero or one neutral update, with A held seven or nine
   updates, and two B-only updates before Right. From each of
   the same roots separately test six, eight or ten neutral
   nudges followed by Right+B under the plant. Compare continuing
   that ground run with a fresh Right+B+A on 7121, 7122 or
   7123, choosing a one-update hold. This is at most 112 changed
   histories through 7130 and 15,000 native advances. Record
   actual survival, the last held camera update, first full
   running speed, Y64 roof or far Y112 step and X/force on
   each useful support.
3. An observed live path with at least 132 integer camera pixels
   and enough ordinary forward motion to reach X1336.625 on
   7152 earns carry. Rank speed and remaining camera hold at
   the exact starting pose. Keep up to three distinct paths.
   Compare continuous Right+B to a fresh jump one, two or
   three updates after a grounded observation, with A held
   two or five updates and optional preceding Left+B when
   already at raw speed 25 or higher. Use at most 39 changed
   carry schedules and 12,000 native advances through 7152.
   For a qualifying 7152 state, retain its exact original-start
   movie for a separate source-pipe and playable 8-1 test.

Preserve both controller ports, commands and simultaneous
directions. Match the restored native controls to E326's pin.
Use up to two independently pinned FCEUX replays from power-on
for the strongest early contact or qualifying release, after
coordination. Keep selected FM2s and compact results here and
bulk native observations under ignored `local/experiments/E327/`.

## Results

The native control matches 12 archived pinned FCEUX observations.
All 16 contact histories reach Y80 support. The predicted force-20
route reaches X1247.375 on 7100 with camera X1130, four updates before
E086's archived support. The western comparison reaches X1243.375
on the same update. Of 88 release histories, only 12 live to 7130.
They all come from the western support and remain at or west of
X1234.8125. None meets the carry gate.

The eastern grounded release with ten B-only updates reaches
X1265.3125/Y80 at raw 14 on 7126, with 135 camera pixels. On 7127
it reaches X1266.1875 as the plant's Y80 box reaches Mario's top at
Y100. The collision occurs before the player clears its horizontal
extent. The tuned release needs earlier acceleration as well as
survival. See [results.csv](results.csv) for selected movies.

## Grounded acceleration follow-up

From the two observed X1247.375/Y80 poses at 7100, let the body give
zero through ten B-only nudges. Run Right+B for 8, 10, 11, 12, 13 or
14 updates, then Left+Right+B for 2, 4 or 6 updates, then Right+B.
At low cached speed, a grounded direction mismatch can reset speed.
Once speed is sufficient, the two directions can keep a different
facing while the solid left-side probe masks Left in horizontal
physics. Check the resulting speed and phase in the actual game.

Use one native batch of at most 396 changed histories and 30,000
advances from the E326 ledge. Compare the moment Mario's box clears
the plant, whether he remains alive on 7132, and the first camera
release. Look for an actual pose with 132 integer camera pixels and
an X1336.625 projection on 7152 even after respecting current raw
speed. Up to three such roots earn the 39-case planned continuation.
Pin the strongest early body and, when distinct, the best new route
past the plant from power-on in FCEUX.

### Verified grounded result

The grounded batch completes **396** histories in 28,173 native
advances. Sixty-six pass the plant and remain in normal control
through 7132. The fastest clears the plant on 7126 at
X1267.9375/Y80, raw 25 and 125 camera pixels. It reaches X1278.25,
raw 30 on 7132, with the same 125 pixels. Even instant running cap
for the remaining 20 updates gives at most X1328.25 on 7152,
8.375 pixels short of the ordinary pace gate. The widest live
release reaches X1274.5 and 130 camera pixels on 7132. None
qualifies for a source continuation.

Original-start FCEUX confirms the [7100 body foothold](candidates/early-body.fm2)
and the [fastest plant clearance](candidates/under-plant.fm2).
All 78 overlapping full-RAM observations match native playback.
The earlier body support and rightward ground clearance are verified
local progress. The source and next playable timing remain unmeasured
for these movies. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E327-four-two-earlier-tall-pipe-body/tall.py scout
python3 -B experiments/E327-four-two-earlier-tall-pipe-body/tall.py pin
python3 -B experiments/E327-four-two-earlier-tall-pipe-body/tall.py report \
  | diff -u experiments/E327-four-two-earlier-tall-pipe-body/evidence.json -
```
