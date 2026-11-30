# E365 · Bound the lift-side camera hold in 4-2

E130's original-start `fast-far-floor.fm2` leaves the first brick
area at running speed. It reaches X1103.0625/Y176 at raw speed 40
on 7038 and gives E136 51.4375 pixels of allowance against the
ordinary source approach. Its camera gap is 112 integer pixels.
Test whether the descending lift can turn the position lead into
the 132-pixel gap needed for the intended source entry.

R000 is the parent. The screen for the ordinary source continuation
is X1336.625 at raw 40 and 132 integer camera pixels on 7152. An
early result must keep the actual 47/0 destination through a source
latch on or before 7160, enter the World 8 pipe by 7710, and reach
playable 8-1 by 7912. A faster full run needs the original-start
calibrated displayed axe.

## Starting point and pretrial observation

Use the pinned E130 `fast-far-floor.fm2` and its full RAM trace in
`local/experiments/E130/fceux-fast-far-floor-001`. Take the running
prefix by the saved frame 6939 and the lift's measured subsequent
phase. The E128 `early-lift-crossing.fm2` retained trace is an
independent control for the lift's bounds and the normal carry.

The pretrial source inspection found that `PlatformSideCollisions`
can call `ImpedePlayerMove` even though this lift's horizontal
platform carry is zero. A bounding-box side overlap might hold the
camera. The same code can move Mario away from the lift and stop
his horizontal motion. A promising right-edge correction has to
clear the gap and regain support on the far shore at X1008.
Those are preliminary source and archive inferences. Recalculate
them below before any gameplay continuation.

## Bounded source and trace verification

1. Pin both original-start movies and full RAM receipts against the
   verified ROM and FCEUX build. Read `LargePlatformCollision`,
   `ProcLPlatCollisions`, `PlatformSideCollisions`, `ImpedePlayerMove`,
   `ScrollHandler`, `DoFootCheck` and the lift movement routine.
   Reconstruct the lift and small-Mario bounds from actual RAM,
   comparing both archived passes during their common lift window.
   Pin the normal 4-2 far-shore columns in E025 and the live block
   buffer. Determine shallow support on the two floor rows and
   the deepest sample that can still support Mario.
2. Bound a single west-side stop, a right-edge stop with successive
   inward one-pixel corrections and two spatially separated stops.
   First grant maximum ordinary friction and favorable force, fresh
   16-update camera holds and a legal landing where geometry allows.
   Use the checked open-area speed cap and an optimistic early
   slowdown for the first eastward correction. Bound the latest
   useful contact from the 7152 position gate. Compare the measured
   lift phases through 7025 only. Treat the saved camera gap of 112
   as an approach condition before a new hold. Compare reach to the
   first X996 far-shore foot sample, each shallow landing band, and
   the actual integer separation. Include favorable low vertical
   speed, a walk-off or jump recontact at the right edge, and the
   effect of granting an early landing on the platform. For ordinary
   dry launches from the Y112 and Y176 west-side supports, use all
   three launch classes and distinct continuous A holds through 33
   updates. End the arithmetic at 100,000 movement and geometry
   checks. Report any excluded phase or unverified route explicitly.
3. If a predicted contact still admits live shore support and the
   source pace and gap, derive at most four explicit input prefixes
   from the nearest pinned E130 lift approach. Try at most 64
   controller histories through 7044 with up to 20,000 native advances
   during the gap setup and recovery. Use the identified contact,
   A hold, and short direction changes only. Measure the actual
   lift side, first shore support, last held camera update, speed,
   and 7044 pace. Independently confirm one qualifying movie from
   the original start in pinned FCEUX. A surviving 7044 pose earns a
   separately bounded source and World 8 timing continuation. Keep
   all other controller 1 rows, both controller ports, and original
   movie commands. Keep bulk observations under `local/experiments/E365/`.

## Result

The lift is active at the pinned 6939 root. Both archived movies
agree on all **48** lift-box observations from 6978 through 7025.
Mario's small-player box and the lift's X940–988 box confirm the
right-side correction interval at integer X977–985. The lift
never adds horizontal carry. The eight archived shoreline columns
match the live block buffer on the far-shore approach. The first
right foot reaches the far shore at X996. Shallow support is possible
at Y176–180 and again at Y192–196 on the lower floor row.

The comparison completes **11,441** offline checks. A single west
stop from gap 112 reaches at most **125** camera pixels before the
hold ends. Two spatially separated resets cost at least **52.25**
pixels even with a favorable one-pixel east correction on the second,
against **51.4375** available. The first eastward stop can occur no
earlier than **6994** after the favorable brake, and the last useful
one for the ordinary source pace is **7001**.

With the single-stop camera budget of X868, the best-case first
approach to X996 has Y202. Even relaxing that camera constraint to
check a later shoreline refresh, the best case has **Y199**, three
pixels below the deepest shallow support. The next descending foot
is still deep or below the background collision limit. Walking clear
of the lift to the east already moves the camera to at least X874.
A fresh jump from the lift top while within its horizontal span
leaves the box from above and samples the top band on return before
descending far enough for a side correction.

The dry profiles cover the three launch classes from both western
support heights, continuous A holds of 1–33 updates, and the ordinary
run-off. The two additional medium holds at 34 and 35 updates first
reach even the earliest possible side height on their 51st update,
at vertical speed +4. After 35 held updates the rise has ended and
longer holds share that falling profile. This covers the recorded
lift phase, dry movement, and the ordinary source approach. No input
met the native test gate. No emulator or timing replay ran.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
python3 -B experiments/E365-four-two-lift-side-bound/lift.py \
  | diff -u experiments/E365-four-two-lift-side-bound/evidence.json -
```
