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

Gameplay pending.
