# E420 · Check a later lift phase on the fast 4-2 approach

Parent record R000. E311 takes the intended 47/0 source pipe on
7161, the World 8 pipe on 7711 and starts playable 8-1 on 7933.
Test whether a different phase of the descending lift can supply the
camera separation for an intended source latch by 7160. Any full
gain needs real World 8 entry, playable 8-1 and the calibrated axe
in original-start FCEUX. Only ordinary NES controller movement and
read-only emulator observations are in scope.

## Starting states and hypothesis

E365 gives the frontmost observed E130 fast floor 51.4375 pixels
of pace to spend by the source approach. A stop in the lift's east
side band at world X977–985 can supply extra separation, but even
its favorable far-shore foot reaches Y202 under the camera limit.
The deepest shallow support window ends at Y196. E365 uses the one
phase shared by its E130 and E128 pinned passes. The lift descends
at 240/256 pixels per active update. A later spawn can put it higher
at the same forward pace, potentially leaving a shallower contact and
an earlier support on the east shore. Delaying the whole player route
can cancel the height change, so compare position and phase together.

## Bounded comparison

1. Reproduce E365's pinned controls, phase, horizontal bounds and
   X996 far-shore foot gate. Check the verified normal 4-2 enemy
   stream, `ProcessEnemyData`, `MoveLiftPlatforms`, `PlatformSideCollisions`,
   `ImpedePlayerMove` and scroll order. Verify the first source
   camera at which the ordinary lift can load, and whether the
   area parser or slots can defer it. Deduce the spawn frame from
   the pinned lift Y and fraction and compare with any observed
   inactive-to-active transitions in the same traces. Record the
   upper bound between our phase shift and real movement changes.
2. Reuse E365's right-side contact bounds with a lift release clock
   from four updates earlier to twelve later. Cover its top boxes
   in every relevant contact update. Recompute the minimum time to
   shore, the first Y176–180 or Y192–196 support, the camera ceiling,
   and the generous running pace on 7152. Check whether shifted
   boxes admit any newly favorable dry rising or slow contact
   instead of assuming speed +4. If necessary keep unknown fall
   classes as allowances. Retain the first permissive spawn/pace
   pairs and their earliest permissible camera and date. Also
   measure what pre-stop gap would let a single west-side stop
   reach 132. Allow 500,000 arithmetic or motion checks.
3. Authenticate and compare up to 24 complete original-start FCEUX
   observations from E128, E130, E147, E183, E218, E311 and E320
   whose sample windows overlap 6880–7045. Inspect at most 180,000
   rows and 150 MiB of trace data. Compare the exact lift Y, fraction,
   camera, area parser and actor slots at spawn when observed, and
   the forward cap of each player history when it can approach the
   lift. Keep pairs from the same movie together. For a missing
   window, compare only the actual rows and give remaining ordinary
   movement cap. A synthetic phase shift remains a requirement for
   new controller preparation. Compare the necessary earlier camera
   delay to the measured camera envelope at initial lift activation.
4. A measured phase/pace pair that passes joint necessary checks
   earns a separately retained carry from its pinned root. Allow
   up to 96 changed ordinary controller histories through 7045
   and 25,000 native advances, starting with checked lift jump and
   contact dates. Retain both simultaneous direction pairs and all
   controller 2 and movie command rows. Pin at most two useful
   altered histories from the original start. An actual running
   bridge with 132 integer camera pixels earns a separately bounded
   source and World 8 continuation. Keep bulk output under
   `local/experiments/E420/`.

The phase sweep is a necessary screen for one ordinary lift stop.
The archive constrains only its observed starts and does not grant
independent access to its best phase and best position. Changed
actors, additional platform landings and unobserved early camera
histories remain separate.
