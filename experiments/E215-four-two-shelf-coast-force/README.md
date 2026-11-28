# E215 · Vary the running remainder before the 4-2 brick strip

E122 enters the correct source pipe on 7161 and the World 8 pipe on
7711. A correct source latch by 7160 can test the estimated 7710 cutoff
for playable 8-1 on 7912. The actual next playable level and the
calibrated original-start displayed axe decide any run-time saving.

## Starting state and hypothesis

Start from E130's original-start [earlier-thin-strip movie](../E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2)
through 6850. It shares all input rows through 6885 with the pinned
[earlier shelf landing](../E130-four-two-shelf-descent/candidates/early-shelf-ground.fm2)
and all rows through 6922 with the pinned
[fast descent](../E130-four-two-shelf-descent/candidates/fast-descent.fm2).
Their original-start FCEUX traces show 35 capped airborne Right
updates on 6851–6885 and 35 on 6887–6921. Both directions of motion
and facing are right. At the ends of the jumps Mario lands on 6885 at
X720.5625/Y112 and on 6921 at X810.5625/Y176, at raw speed 40.

The verified `LRAir` and `ImposeFriction` paths make Right add 228
to `$0705` modulo 256 while actual speed remains capped. Airborne
coasting skips that addition. Removing one Right input while keeping
A and B changes the predicted force remainder by −228 mod 256, so
64 consecutive removal counts span all 64 remainders divisible by four.
The fixed launch on 6886 and running step on 6922 also leave speed 40
on the retained line. The real game observations will check the same
position, height, facing and camera at both landings and the force on
6922. This carries the remainder to the second-strip contact instead
of varying only the inputs after it as in E195.

The [E130 low route](../E130-four-two-shelf-descent/README.md) reaches
X864.875/Y134 at camera 745 on 6948 after its last inward correction.
On 6963 it reaches X876.75 while the camera is still held at 745. One
quarter pixel would set 132 integer pixels of separation. Its X916.8125
at raw speed 40 on 6982 already clears the position cutoff, with 131
camera pixels. The earlier fractional change may alter the exact
second-strip contact and the running restart after it.

## Finite controller comparison

For n=0 through 63, clear Right on the last n updates of the ordered
list 6851–6885 and 6887–6921. Keep A and B exactly as recorded. Leave
the fresh jump on 6886, the running step on 6922, and all other approach
rows unchanged. For each count use one of three side timings. Keep the
isolated Right+B pulse on 6947, move it to 6946, or move it to 6948.
When moving it, leave B alone on 6947. Retain the continuous Right+B
restart on 6949 and all other inherited inputs. Keep controller 2,
reset commands, and the rest of the original-start movie.

The 191 distinct changed schedules plus the automatic parent and
restoration check end at 6982, with a ceiling of 32,326 native advances.
Record the capped motion and force through 6922, the last side correction,
the final held update with timer 1, and camera separation and X on 6982.
Measure a 132-pixel hold using integer player X minus camera X while
the camera remains held. A live route on 6982 needs at least X911.625
and 132 integer pixels of separation to qualify for the ordinary source
approach. A qualifying route earns original-start FCEUX verification and
a separately defined carry across the gap and into the correct pipe.

The preflight verifies the exact movie, trace and source hashes and
checks the bounded harness configuration without gameplay. Generated
configs, unselected movies and full observations stay under ignored
`local/experiments/E215/`.

```sh
python3 experiments/E215-four-two-shelf-coast-force/coast.py check
python3 experiments/E215-four-two-shelf-coast-force/coast.py play
python3 experiments/E215-four-two-shelf-coast-force/coast.py inspect
```

## Result

The native run completed 192 histories and one restoration check in
32,326 advances. All 191 changed histories retained the measured capped
movement through 6922 and matched the predicted force. Together they
produced all 64 remainders at 6922. Of those histories, 139 cleared the
position threshold on 6982 and 35 kept 131 pixels of camera separation.
Every history fell short of 132 both at the last held sample and on 6982.

The [closest changed coast](candidates/closest-changed-coast.fm2) clears
Right on 6913–6921 and moves the isolated Right+B press to 6946. Its
force on 6922 is 40, four below the parent, while X813.0625, Y176,
camera X701 and raw speed 40 match the parent. Its final side contact
still occurs on 6948 at X864.875/Y134. The last held frame is 6963 at
X876.75 and camera X745, tying the parent's hold and missing 132
pixels by one quarter pixel. On 6982 it reaches X916.75 at raw 40,
with camera X785 and separation 131.

The two changed histories that only move the Right+B press tie the
parent at X916.8125 and separation 131 on 6982. The farthest native
route reaches X917.4375 with 130 pixels on 6982. It coasts for 24
updates and moves the press to 6948. Its final side contact comes
one frame earlier, on 6947, and the last hold comes on 6962.

The original-start witness matches all 116 native full-RAM samples
in pinned FCEUX. The first FCEUX process timed out before writing
observations and the second completed through 6982. No controller
history qualified for the ordinary gap-to-source carry. The movement
and contact geometry outside the specified input windows remain open.
See the [compact evidence](evidence.json) for hashes and exact scores.

```sh
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 experiments/E105-eight-four-nearer-fish/verify.py \
  --movie experiments/E215-four-two-shelf-coast-force/candidates/closest-changed-coast.fm2 \
  --out local/experiments/E215/fceux-coast-09-6946-002 --start 6850 --end 6982
python3 experiments/E215-four-two-shelf-coast-force/catalog.py \
  | diff -u experiments/E215-four-two-shelf-coast-force/evidence.json -
```
