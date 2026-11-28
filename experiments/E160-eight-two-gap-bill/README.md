# E160 · Catch the lower Bullet Bill in the last 8-2 gap

R000 reaches playable 8-3 on 13122 and the displayed
axe on 17,868. The conditional 13101 split needs the
six-interval ending timer by 12828. E159 rules out the
earlier ordinary final bounce even if Mario could meet
the lower Bill down at Y184. E060 demonstrates a separate
flag route from Y192 below a floor. This experiment tests
the lower Bill as an upstream bounce in the last gap to
change the descent into the final stair.

At 12317 R000 has a one-update Y192 foothold near the
east edge of the isolated island, X3261.9375, actual
speed 0, cached speed 21, facing 3 and collision mask 253.
The low gap spans X3264–3295 and has no floor in the
inspected tile map. The lower Bill moves east at 1.5
pixels/update after its 12225 flight. It reaches
X3252.5 on 12355, close enough to overlap Mario at the
western lip with the inclusive boxes. The player and
enemy observations must establish the actual stomp.

A long hop from Y192 can return to Y173–184 while that
Bill passes under the island's east edge. `EnemyStompedPts`
sets vertical speed to −3 and retains the horizontal
state. The critical stair right-side probe begins at X3283
and the foot at X3284. The measured low takeoff's walking
cap makes the ordinary westward ejection a substantial
obstruction. The new contact would have to produce useful
lower support or change the collision sequence. A bounce
by itself does not establish an earlier split.

## Fixed first batch

Branch from the exact stock R000 input history after
12317. Hold A on the next 14–25 updates. Use neutral
horizontal input except for a Right pulse beginning on
12323, 12328, 12334, 12340, 12344, 12348 or 12351,
lasting 1, 2, 3, 4 or 6 updates. Replace all later
updates beginning on 12356 or 12360 with Right+B.
Preserve the A window where it overlaps horizontal
inputs and leave the original controller 2 and movie
commands intact.

Run the 840 distinct histories through 12405, with
the automatic control and restoration check. The
ceiling is 86,413 native updates. Observe the live
lower Bill's defeated-state transition, Mario's
vertical reversal, first stair approach and actual
ground at Y192 and X3284 or farther east. Retain
ignored dumps under `local/experiments/E160/`.
Replay a useful new contact from the original start
in pinned FCEUX and define any downstream experiment
before trying additional input families.

```sh
python3 experiments/E160-eight-two-gap-bill/screen.py --check
python3 experiments/E160-eight-two-gap-bill/screen.py
```

## Observed bounces and contact calculation

The first batch completed 840 changed histories and its
restoration check. A live lower Bill changes to defeated
state on 385 histories. The deepest is X3277.9375/Y183
with raw speed 23 on 12365. The closest post-bounce ground
is X3283.4375/Y192 on 12379. The latter is a contact flag
after ejection, 9/16 pixel short of retained foot support.

Check whether the observed bounces supply a useful slower
descent even with a faster horizontal approach. Read the
exact bounce Y, vertical fraction, positional fraction and
saved gravity for all 385 contacts. Verify the stock byte
recurrence on the next six updates of each saved history.
Then ignore horizontal travel and count every consecutive
descending sample at Y181–191 before Y192. Grant ideal
timing into the wall and raw 40. First contact can then
leave at most X3284.4375 after its westward response.
For every subsequent invalid-foot sample grant a full
eastward pixel without movement cost. The head probe
requires X3288 before the next fresh jump. This
calculation adds no emulator invocation.

```sh
python3 experiments/E160-eight-two-gap-bill/bounce_math.py
```

## Verified outcome

Pinned FCEUX 2.8.0 replays the [deep bounce](candidates/deep-bounce.fm2)
and [closest landing](candidates/first-lower-foot.fm2) from the
original start. Each matches 45 full RAM observations. The
deep bounce reaches X3277.9375/Y183 on 12365 and changes the
Bill's state from flying to defeated as Mario's vertical
speed becomes −3. In the other replay, the bounce on 12357
allows X3282.9375/Y188 at raw 24 on 12378. The next update
grounds Mario at X3283.4375/Y192 after the side response.
On 12380 he loses the ground flag and moves west one
more pixel. No retained foot reaches X3284.

All 2,310 saved vertical updates match the movement
calculation. The 385 bounces contain 18 distinct observed
vertical phases. Each gives at most three descending
invalid-foot samples in Y181–191 before the legal Y192
band. Even with a full-speed first contact and two full
inward corrections, the observed arcs reach at most
X3286.4375 before normal grounding. This is 1.5625
pixels short of the X3288 head probe. That bound applies
to the measured bounce phases. A slower bounce, a new
running lower departure or another lower-floor entry
would need separate evidence.

Both observations end at the gap before the flag. No
earlier 8-3 arrival or calibrated finish is verified. The
[compact evidence](evidence.json) pins the original-start
traces and the calculation.

```sh
python3 experiments/E160-eight-two-gap-bill/catalog.py
```
