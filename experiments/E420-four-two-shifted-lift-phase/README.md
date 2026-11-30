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

## Results

The fixed comparison reproduces the E365 receipt. In the pinned
fast descent the lift first appears in slot 3 on **6892** as the
camera moves from X623 to X626. The room's enemy record is at
X928 and the extended right edge admits it at camera X625. Three
ordinary slots are occupied before the spawn. The free slot uses
enemy data offset 7, advances it to 9 and initializes the lift at
X940/Y80 with zero vertical remainder. The 240/256 step reproduces
all 48 boxes used by E365. The collision box uses the previous
update's lift position. A starting renderer task of 7 can defer
the empty-slot loader. The four fast spawn observations have task 1
on the preceding update and admit the lift as soon as the camera
passes the threshold.

| Lift clock shift | Earliest granted right-shore height at fall speed 4 | Slower contact profiles admitted by the height screen |
| ---: | ---: | ---: |
| 0 | 202 | 0 |
| +5 | 197 | 0 |
| +6 | 196 | 0 |
| +7 | 195 | 0 |
| +8 | 194 | 1 |

The six-update shift is the first to admit the deepest Y196 floor
sample under the original fast pace and camera bound. If the camera
delays the spawn and the player holds that cap line, camera X624
or earlier on 6896 requires at least **124 integer pixels of
separation**. That leaves one update for the renderer-task deferral.
The slower profiles first appear at +8 and remain allowances pending
actual ordered movement and contact. No synthetic phase is a
controller-produced setup.

The archive comparison authenticates **20** pinned observations and
reads **2,690** trace rows. E311 is the only one with an observed
lift at a different phase. It spawns on **6921**, 29 updates later
than the faster routes. Even uninterrupted running from that active
row can reach only **X1336.0** on 7152, 5/8 pixel short of the ordinary
source gate before charging a lift stop. The four runs which record
the fast spawn share the 6892 phase, as do the other 14 observations
with that lift active. Fifteen archive approaches lose the east-side
shore-height check. Four lose the pace check before the height check.

A west-side lift stop needs at least **119 integer pixels** before
contact, camera X815 or earlier and contact by 6980. The strongest
archived approach is E130's upper-strip transfer, from X792.0625,
raw zero, and camera X681 on 6914. Granting two raw units of
acceleration per update and the best subsequent restart reaches a
west-side stop on 6978 with a projected **X1336.1875** on 7152,
**7/16 pixel short** of the pace gate. The bound grants the collision
height. The replayed prefix itself does not make that lift stop.

The complete phase and archive comparisons use **205,716** checks.
No archived phase and movement pair qualifies for a changed movie.
The tested families cover a single lift stop from the authenticated
starts and the stated synthetic clock range. A new approach with
enough pace and a delayed lift remains a separate controller test.
The verified World 8 pipe entry stays on 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
python3 -B experiments/E420-four-two-shifted-lift-phase/phase.py \
  | diff -u experiments/E420-four-two-shifted-lift-phase/evidence.json -
```
