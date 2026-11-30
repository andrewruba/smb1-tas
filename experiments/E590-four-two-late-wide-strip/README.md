# E590 · Carry the 136-pixel camera hold through the lower strip

R000 is the displayed-axe reference. E586's
earlier second-brick footing is already at raw
40 and trails E582 by 37/16 pixel on the bridge.
Ordinary capped travel preserves that deficit.
The short walking arc in E586 also exposes a
different physical branch. It hits the X864
brick below its top on 6975, stopping at
X851.375 with camera X719. E163 and E307's
recoveries start substantially earlier and
on different brick contact states.

At the actual late stop the solid tile clears
the right collision bit. The following update
either lets the speed stay zero or can use
Left to change the carried force and moving
direction. Coasting while capped on the
approach can preserve X and set up a different
residual force through the same correction.
Test the real side recovery and lower support.

## Bounds

1. Authenticate E586's native receipts for the
   walk-6946-a2 and walk-6947-a1 histories,
   plus the E582 original-start control. Start
   from their same actual 6975 stop at camera
   X719 and Y133 or Y134. Remove Right while
   retaining B on the last zero to seven
   capped updates ending on 6974. Then keep
   Right+B on the measured stop update and
   use Right+B or Left+B on 6976, when Right
   is blocked. Hold Right+B through 7021.
   At most 32 movies, including the unchanged
   wide phase comparisons, and 12,000 native
   advances. Verify the actual first stop,
   its vertical phase, first lower support,
   last held X, and first raw 40. Rank actual
   later X at gap at least 133.
2. If one of the two best recovered branches is
   on the dry Y176 floor at raw 40 and X900 or
   farther east, compare fresh Right+B+A on
   that first update's successor or one later.
   Test A3, A5 and A7 on up to two measured
   roots through 7055. Use the measured floor
   and visible lift. Allow up to 12 movies
   and 10,000 native advances. Keep a new actual
   capped shore with wider separation or a
   faster cap recovery at equal gap.
3. Pin one best real fractional or camera
   gain from the original start. If none
   makes dry shore, pin at most one faster
   equal-gap cap recovery as a diagnostic.
   Score an earlier source only if the capped
   position is sufficient to reach X1348 by
   7160 and retain 47/0 through descent, World
   8 by 7710, playable 8-1 by 7912 and an
   earlier calibrated displayed axe.

Preserve controller 2, commands and opposing
directions. Keep bulk files under ignored
`local/experiments/E590/`.

### Jump from actual moving-lift support

The first continuation batch gives real
cap-speed top support even though holding
Right+B after the landing eventually takes
Mario off the east edge below the shore.
Use the earlier A3 lift path from each of
the two recovery leaders. Observe the
player and lift boxes and require an actual
top-support flag and dry jump state. Test
fresh A1, A3 or A6 on the successor of the
first supported update or three or six
updates after it, when still supported
at raw 40. Allow 18 changed movies and
11,000 native advances through 7080.
The existing one-witness allowance is for
the best live wider shore. Use a separate
original-start receipt for that verification.

## Results

All 32 recoveries preserve the first side
stop at X851.375 and camera X719. Left on
6976 spends position and acceleration.
The best run uses **B alone on 6974**
and Right+B through the stop and release.
At the last held update, 6990, it reaches
X862.125 instead of X861.875 and increases
the integer gap from 142 to **143**.
It reaches raw 40 on 7011, one update
earlier than the matched uncoasted route.
On 7012 it holds **X905.1875**, a gain of
**11/16 pixel** at full speed.

The first lift approaches produce actual
top support with the short jumps. On the
winning line, A3 on 7012 lands on the
moving lift at X967.6875 on **7037**.
Continuing Right+B off the east edge
leaves Mario below the dry shore. Fresh
A while supported carries him across.

| Checkpoint | X | Raw speed | Camera gap |
| --- | ---: | ---: | ---: |
| Last held update, 6990 | 862.125 | 21 | 143 |
| Lower-strip pace, 7012 | 905.1875 | 40 | 143 |
| Lift support, 7037 | 967.6875 | 40 | 143 |
| First dry shore, 7056 | 1015.1875 | 40 | 143 |
| Shore checkpoint, 7080 | 1075.1875 | 40 | 143 |

All 18 new rehops reach the dry shore
and keep running cap throughout the
continuation from 7012. The earliest
support uses **A1 on 7038**. It stays
3/16 pixel ahead of the second recovery
leader with the same launch and rehop
dates. Original-start FCEUX matches all
194 native samples of the [retained FM2](candidates/late-wide-shore.fm2).
The three batches use 31,429 native
advances for 62 changed movies and
their restored controls.

Even with uninterrupted raw 40 from
7080, the wider route reaches X1275.1875
on 7160. It is 72.8125 pixels short
of the source mouth. This is a verified
wider-camera recovery through dry shore.
No source timing replay qualifies.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E590-four-two-late-wide-strip
python3 -B "$experiment/strip.py" | diff -u "$experiment/evidence.json" -
```
