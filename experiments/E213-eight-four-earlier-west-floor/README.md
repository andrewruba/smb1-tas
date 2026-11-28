# E213 · Cross the 8-4 decorative pipe without landing on it

R000 reaches playable room three on 16354, first supports on the high
decorative pipe on 16422, grounds west of the water pipe on 16449 and
grounds east of the water pipe on 16501. It loads water on 16515,
enters the pipe on 16549 and starts playable water on 16719. A timing
gain requires the actual correct entry by 16548, playable water by 16718
and a calibrated displayed finish before 17,868 from power-on.

## Route and source prediction

E083 and E189 cover opening acceleration and the initial short hop.
Their second jumps in the hop setups use long holds and aim for the
high pipe at X3264–3295 / Y128. E067 leaves from that pipe and can tie
E066's first water-pipe support on 16472. E039 and E066 begin their
outgoing jump tests after R000's 16449 floor landing. E185 and E198
start from established water-pipe approaches and first reach the lower
floor with the correct destination on 16506 and 16505, respectively.

The verified room data place raised floor at X3168–3263, with small
Mario supported at Y128, before the decorative pipe. The foot probes
at X+3 and X+12 can still support him on the decorative pipe while
integer X is at most 3292. From exact R000 through 16379, release A
on 16380 but continue Right. Keep Right through 16395. The vertical
recurrence predicts floor support at X3188.25 on 16395 while horizontal
speed remains 40. Continue Right+B and take off on 16406 with
Right+B+A for 14 updates. The predicted descending values are Y95
at X3290.75 on 16436 and Y99 at X3293.25 on 16437 with both feet past
the pipe. The first unimpeded lower-floor sample reaches Y131 on 16445,
where the floor should snap Mario to Y128 at X3313.25. This would give
four extra updates of grounded launch runway without a horizontal lead.
The calculation uses `CheckForJumping`, `JumpSwimSub`, `ImposeGravity`,
`DoFootCheck` and `LandPlyr`. Actual terrain and enemy contact must be
observed.

## Bounded controller scout

**West floor.** Use exact R000 through 16379. Count the inherited A
edge as the first held update and try total holds of one, two or three.
After the new release keep Right through 16395. Use Right+B thereafter
through 16449 except for the fresh A. Try every press on 16403–16410
with 12–17 held updates, including the predicted 16406/14 and its
immediate timing and hold neighbors. Run all 144 changes with a
direct and restored R000 comparison, at most 26,599 native updates.
Measure raised-floor and high-pipe support, then Y128 floor west of
the water pipe. A continuation must reach that last floor through
16448 at raw speed 40 without the intervening high-pipe landing.

**East floor and camera.** Keep up to three distinct actual west-floor
poses, ordered by arrival frame and camera progress, retaining distinct
horizontal force and vertical fraction pairs. Follow their exact
original-start input prefixes through the measured west floor. Explore
takeoff on 16446–16449 with respective A holds of 29–31, 28–30,
27–29 or 26–28, and compare takeoffs 16461/15 and 16462/14. A takeoff
must be later than the measured support. Use either no facing change
or one preceding grounded Left-only input when at least one supported
update is available. From the A edge keep Right+B, with one alternative
coasting with B alone from the third airborne update. Keep the
respective A hold. Continue forward or begin Left+B braking on
16491, 16494, 16497 or 16500. No new return jump or Down request is
included. The maximum is 840 changed schedules through 16518 with a
direct and restored R000 comparison, at most 133,417 native advances.

Observe the physical east floor, actual water selection, and all loaded
floor states. Preserve a representative of the earliest cap-speed
physical landing, the earliest real water selection, and the best
loaded recovery by remaining westward distance. Compare exact X,
camera, horizontal raw speed, force and facing for those observations.
Use E134's permissive ground-speed projection for comparing already
loaded floor poses. It grants a suitable return jump, landing and Down
at the deadline. It supplies a ranking only. A new east floor or
meaningful camera/return state earns original-start pinned FCEUX
playback. Actual pipe and finish timing would be a separately bounded
continuation.

```sh
python3 experiments/E213-eight-four-earlier-west-floor/scout.py check
python3 experiments/E213-eight-four-earlier-west-floor/scout.py west
python3 experiments/E213-eight-four-earlier-west-floor/scout.py east
python3 experiments/E213-eight-four-earlier-west-floor/scout.py inspect
```

Generated configurations, observations and unselected FM2s stay under
ignored `local/experiments/E213/`.

## Results

All 144 west histories and the restored comparison complete.
Sixty-three skip the high pipe landing and reach the west
floor at raw speed 40 before 16449. Eighteen reach it on
16445. The [predicted route](candidates/west-floor.fm2)
supports on the raised floor on 16395 at X3188.25 and crosses
the high pipe without landing. Pinned FCEUX verifies west
support on 16445 at X3313.25, camera 3201 and speed 40.
The route gets four more grounded updates on the same running
line as R000.

All 750 east histories and the restored comparison complete.
The earliest cap-speed lower floor ties R000's 16501.
The game selects water in 684 histories, including 576
beginning with new outbound jumps on 16446–16449. In 216
histories it does so on 16503 while grounded. The
[selected early load](candidates/early-selection.fm2)
matches the earlier E066 selection frame with different
ground support. The [selected recovery](candidates/early-loaded-return.fm2)
selects water on 16508 while grounded and turns left on
16512 at X3459.0625, raw speed -2 and camera 3347.
The three original-start FCEUX replays match all 111 full-RAM
samples shared with their native counterparts.
These comparisons end at the approach and loaded turn states.

## Follow-up: leave the observed loaded east floor

The native approach scout's earliest grounded water selection is on
16503 at X3457.0 moving east at raw 33. A different route selects water
on 16508 at X3457.1875/Y128, camera X3345, raw eastward speed 14 and
horizontal force 108. It reverses on 16512 and reaches the common
16518 comparison at X3457.0625 and raw −7. The same relaxed E134
projection from 16518 places this history at X3398.0625 on 16548.
The pinned E198 and E185 poses project X3397.5625 and X3394.375 from
the same update, respectively. The distinct opportunity is the earlier
loaded floor, which permits a different braking and launch sequence.

Pin the E213 east archive digest. Include the observed 16508 seed and
earliest loaded floor. On the common 16518 horizon retain one leader
per raw speed and facing, ordered by relaxed deadline position and X.
Use up to six such histories, taking both their observed 16518 state
and first loaded floor. Restrict all model seeds to actual loaded Y128
ground between X3422 and X3506.9375 with open collision and zero
scroll lock and side timer. Verify the ground recurrence against the
two pinned witness histories' matching native floor observation
intervals before expanding any input choices.

Use E198's ordinary grounded controller arithmetic with Left, Right,
B, Up and Down combinations. Keep the furthest-west X for an equal
frame and exact movement state. Apply the same ground extent and
optimistic deadline cut, retaining states that could reach within eight
pixels east of X3404.9375. Limit the screen to 15 million updates and
150,000 retained states in a layer. Mark the comparison incomplete if a
limit is reached. At each takeoff from 16525 through 16534, choose up
to four distinct in-air preparations: one leader each for cached speed
19–24 or at least 25, and for facing left or right. Require actual model
movement west at raw magnitude at least 19 before the jump. These
classes retain a potential running jump or faster initial airborne
acceleration. Ground preparation still needs real playback.

Reconstruct each selected exact controller prefix and its modeled
ground sequence. Try Left+B+A for five through ten updates and then
Left+B or B-only through 16547. Use Down alone or Left+B+Down on 16548
and Down alone on 16549–16550. The upper limit is 960 changed schedules,
one direct and one restored R000 comparison through 16723, at most
347,307 native advances. All edits end on 16550 and the original movie
supplies subsequent inputs. Observe actual jump support and cache, the
correct water pipe on 16548 or later, and playable water. Pinned FCEUX
from power-on must reproduce a qualifying latch and arrival. An
earlier playable water route earns a verified continuation to the
calibrated displayed axe and ending.

```sh
python3 experiments/E213-eight-four-earlier-west-floor/return_scout.py check
python3 experiments/E213-eight-four-earlier-west-floor/return_scout.py screen
python3 experiments/E213-eight-four-earlier-west-floor/return_scout.py play
```

### Return calculation result

The comparison matches 25 archived game updates and completes
1,047,776 modeled transitions from 14 observed starts. Its
best selected takeoff is on 16532 from X3446 at raw speed
-19. Even granting the return jump, acceleration, landing
and Down, the projected X3409.75 on 16548 is **4.8125 pixels
east** of the mouth. The separate native jump continuation
was interrupted before it ran. No earlier pipe, playable
water or full finish was observed. The verified result is
the earlier west support and the changed loaded floor.

```sh
python3 experiments/E213-eight-four-earlier-west-floor/catalog.py \
  | diff -u experiments/E213-eight-four-earlier-west-floor/evidence.json -
```
