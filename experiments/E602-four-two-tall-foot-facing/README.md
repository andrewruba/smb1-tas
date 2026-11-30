# E602 · Carry left facing from the earlier tall-pipe foot

R000 is the displayed-axe reference.
E596 reaches the wide tall pipe on
7113 at X1238/Y64/raw40, one update
before its predecessor. It walks
one update before the 7115 rehop,
then lands on the source on 7151
and enters the intended room on
7161. E596 compares jump dates
and cap coasts. E566's broad force
sweep uses a right-facing footing.
Use E596's new actual grounded
update to set left facing before
the rehop while keeping the running
cap. Land-air steering preserves
the facing, which doubles the first
ordinary braking adder when Mario
lands still moving east.

The original-start E596 trace
has X1347.0625 and raw 18 on 7159.
The inherited next step is X1348.0625
with raw 16 and one saved scroll
pixel. That full pixel would still
scroll with an extra position
fraction. A different brake must
both reach the mouth column and
slow the effective Down below
one pixel.

## Bounds

1. Authenticate E596's retained
   movie and original-start trace.
   Check the actual 7113 and 7114
   support, the source terrain,
   the 7151 footing and the
   inherited 7160 step. Verify
   the E289 recurrence on all ten
   supported updates through 7161.
   Use its conditional extra-X
   diagnostic on that one exact
   floor for the minimum extra
   fraction by 7160.
2. From the actual 7113 tall foot,
   use Left or Left+B on 7114.
   Keep the existing A8 on 7115,
   selecting Right, B alone or Left
   with A on the launch while
   preserving the original B.
   Compare one additional B-only
   horizontal coast on 7116 or no
   additional coast, preserving A.
   Otherwise keep E596's animation
   and movement through 7153.
   Allow 12 changed native movies
   and 8,000 advances. Measure the
   actual source foot, including
   any tiny loss in X and retained
   left facing, force and cache.
3. Compare only the distinct new
   observed supported motion states
   on 7151. Use the E289 extra-X
   check at camera X1216 and the
   E557 same-date maturity ordering
   at X1215 and X1216. Allow at most
   one million combined movement
   checks. Rank a genuine 7160
   zero-scroll Down first, then a
   strictly better actual 7159
   preparation for 7161 at the
   matching camera limit. A useful
   leading controller sequence
   earns one original-start FCEUX
   replay through 7240. Require
   47/0 during descent and compare
   actual World 8 by 7710, playable
   8-1 by 7912 and calibrated
   displayed axe before scoring
   a frame-rule gain.

Preserve both ports, commands and
opposing directions. Keep bulk
traces under ignored
`local/experiments/E602/`.

## Results

The incumbent matches ten dry movement
updates through 7161. The exact 3,354-step
7160 calculation finds no zero-scroll
entry. Its minimum extra position with
a tuned brake is **20/16 pixel**.

All 12 native movies keep X1240.5 and
raw 40 on 7114 while setting facing
left. They give five distinct dry
source movement states. The full-speed
handoff with Right+B+A on 7115 and no
extra coast reaches X1333/Y128 on
7151 with left facing and force 168.
Its minimum 7160 deficit is **18/16
pixel**. That is a conditional
improvement of 2/16. It does not
move the physical cap line farther
east on 7151.

The strongest actual 7161 preparation
uses **Left alone on 7114, Left+B+A
on 7115, and B+A on 7116**. The
two-step takeoff delay in speed costs
4/16 at the source foot. Its different
facing and force admit an alternative
ground brake at camera X1216. This
matches E435's existing wider latch
with E596's earlier tall-pipe setup.

| Checkpoint | E596 X / raw | E602 X / raw | E602 camera |
| --- | ---: | ---: | ---: |
| Dry source foot, 7151 | 1333 / 40 | 1332.75 / 40 | 1199 |
| Before the final brake, 7159 | 1347.0625 / 18 | 1347.9375 / 19 | 1214 |
| Through the mouth column, 7160 | 1348.0625 / 16 | 1349 / 17 | 1216 |
| Zero-scroll Down, 7161 | 1348.9375 / 14 | 1349.9375 / 15 | 1216 |

On 7160 the retuned line still
advances two integer camera pixels.
On 7161 the [retained original-start
movie](candidates/earlier-tall-facing.fm2)
enters with saved scroll zero and
retains 47/0 throughout descent.
Intended room control begins on
7236. Its replay matches all 39
native preparation samples. The
native batch takes 7,673 advances
and the exact movement comparisons
take 134,324 checks. No tested
phase gives an earlier source latch
or frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E602-four-two-tall-foot-facing
python3 -B "$experiment/facing.py" | diff -u "$experiment/evidence.json" -
```
