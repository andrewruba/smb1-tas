# E597 · Check the deep first foot on the early 4-2 shore

R000 is the displayed-axe reference. E594's
6976 A3 lands on the far shore on 7015 at
X1000.0625, raw 40 and gap 131. The right
foot reaches the X1008 floor column once
integer Mario X reaches 996. E590 verifies
that a real low-brick reset can yield gap
143, with a large loss in source pace.
E064 observes a repeated deep far-shore
foot in a different category and lift phase.
E365's lift-side bound opens from gap 112.
This test attempts the first far-shore
foot directly from the actual fast gap-131
shelf, where the shorter descent may
reach the floor edge below its shallow band.

The stock small Mario foot uses X+3
and X+12 at Y+32. The right foot can
land on the Y208 ground row from Y176–180.
A deeper descending foot takes the
horizontal correction path. That path
can stop movement and refresh the
16-update camera hold. The scroll runs
before the foot probe. Check the actual
new camera gap and the movement charged
to obtain it.

## Bounds

1. Authenticate E594's selected original-start
   replay, its two best equal-date direct
   approaches and E590's original-start
   recovery. Compare actual shore X and
   camera at 7014–7020 and identify the
   loaded X1008 Y208 floor edge. Read
   `DoFootCheck`, `ImpedePlayerMove`,
   `ScrollHandler` and the vertical lift
   movement. Use E594's original prefix
   through 6974 and the actual lift phase.
2. From the existing cap approach, use one
   A2, A3 or A4 on 6975–6977. Compare
   uninterrupted Right+B or four through
   six Left+B updates ending on 7013.
   Resume Right+B immediately. Preserve the
   other bit fields, player two and commands.
   Compare 36 movies and at most 9,000
   native advances through 7023. Record
   shallow foot, any deep or side reset,
   its actual position and remaining cap
   pace, and the vertical lift's top flag.
3. Compare a real reset with E222's favorable
   ordinary bound. Allow two raw units of
   eastward acceleration per update, up to
   40, or a whole-pixel east correction
   with a speed reset on any nonterminal
   update. Apply the resets from actual
   X on their actual dates and compare
   X1348 by 7160. Check immediate cap
   separately to show the setup cost.
   Limit to 100,000 horizontal updates.
   A physically surviving candidate at
   gap 132 or wider that still passes
   the source position screen earns a
   bounded carry and one power-on FCEUX
   verification. An earlier result
   needs 47/0 through descent, World 8
   by 7710, playable 8-1 by 7912 and
   the calibrated displayed axe.

Keep bulk traces under ignored
`local/experiments/E597/`.

## Results

The native playback matches all 50
original-start samples for E594's
retained approach and the identical
fixed-input case. The alternate A10
approach reaches the same X1000.0625
support on 7015. The floor metatiles
confirm air at X992 and solid ground
at X1008 on Y208.

The **36** trial tapes use **8,836**
native advances. Each reaches the far
shore at gap **131**. The first
ground support falls on 7015–7019.
A2 on 6977 is at Y174 on 7014, the
deepest measured arrival at the first
foot column at running cap. The
six-row brake moves the X996 crossing
to 7015. The actual result still
snaps onto the shallow Y176 floor.
No changed tape sets the side timer.

| Actual route | X on 7014 | Y on 7014 | First shore floor | Gap after support |
| --- | ---: | ---: | ---: | ---: |
| E594 A3 on 6976 | 997.5625 | 173 | 7015 | 131 |
| A2 on 6977 | 997.5625 | 174 | 7015 | 131 |
| A2 on 6977, six-row brake | 995.9375 | 174 | 7015 | 131 |
| E590 wider low route | 910.1875 | 161 | 7056 | 143 |

The ordinary E594 cap line projects
to X1362.5625 on 7160. At the tested
shore, an ordinary first reset
empties the speed. The **8,526**
movement comparisons give it a free
pixel east of that cap line on any
first shore update from 7014 through
7023. Even with repeated east
corrections or two units of raw
acceleration on subsequent updates,
the maximum is **X1339.8125** on
7160, **8.1875 pixels short** of the
mouth.

The early shore landing leaves extra
grounded updates at the same world
X. An ordinary first-foot reset
cannot turn them into earlier-source
pace under this bound. No new tape
qualifies for original-start
verification, a source test or a
frame-rule gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E597-four-two-early-shore-deep-foot
python3 -B "$experiment/shore.py" | diff -u "$experiment/evidence.json" -
```
