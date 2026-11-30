# E571 · Carry the farther-east sparse crest into the later stacked-brick hold

R000 is the displayed-axe reference. E479 keeps an
extra inward correction on 6933 and carries gap
133 to the dry shore. E531 checks the later restart
from E479 and E483 phases. E570 generates new
pre-crest forces for the earlier gap-132 restart,
and uses Right+B on 6933 throughout. Its archived
X799.875/Y65 states on 6932 are one sixteenth east
of the retained E479 position. Keeping the later
inward correction on these actual new phases may
carry an extra fraction through the lower-brick
landing or the shore.

## Bounds

1. Authenticate both E570 native archives, the
   original-start E479 witness, and the E479,
   E483 and E531 comparison receipts. Use the
   actual X799.875/Y65/raw-zero states on 6932
   at camera X680 with a 16-update hold. Keep
   distinct physical input, force, vertical
   phase and collision states outside the
   older archived openings. Read the stock
   `DoPlayerSideCheck`, `ImpedePlayerMove`,
   `X_Physics` and `ScrollHandler`.
2. From up to 24 distinct new contact phases,
   copy each archived controller prefix through
   6932, then use B alone or Left+B on 6933
   and copy the retained E479 restart on
   6934–6964. Preserve commands and both pad
   histories elsewhere. Allow at most 48
   changed movies and 11,000 native advances.
   Match the actual 6932 observations and the
   restored E479 control. Measure the inward
   correction, actual 6944 lower footing,
   last held position and capped X on 6964.
3. From actual dry 6944 support with camera X680
   and timer five, compare the E531 ground and
   independent airborne direction recurrence
   to 6964. Allow its eight-million-move and
   150,000-state limits. A new cap fraction
   earns up to 12 shore comparisons with the
   inherited edge hop and neighbors through
   7054. Pin one useful new dry landing or
   held position from the original start even
   if only the earlier setup improves. A true
   shore advance can try one matching E552
   lift-and-vine suffix and its exact brake
   through 7168. Any actual earlier correct
   source needs 47/0 through descent. Compare
   World 8 by 7710, playable 8-1 by 7912 and
   calibrated displayed axe before scoring a
   frame-rule gain.

Preserve simultaneous directions, controller 2
and FM2 commands. Keep bulk traces under ignored
`local/experiments/E571/`.

### Let the running timer expire before setting right facing

The first results give the extra sixteenth on the
6933 side correction. On 6925, the old facing 3
doubles the walking adder, and the raw −1 reverse
leaves less residual force than the baseline's raw
−2 reverse. That loss can erase the lead on the
lower floor. If the timer has expired before 6901,
Right without B can set facing 1 at the walking
cap. Right+A without B on 6902 keeps that cap
through the start of the walking jump.

Use the exact E479 and E474 prefixes through
6887 and their stock difference on 6888. Clear B
while keeping Right on 6891–6899, where the old
running timer can maintain raw 40. Keep the
stock 6900 Left+Right+B, use Right on 6901
and Right+A on 6902. Through 6918, compare
zero to fifteen consecutive B+A cap coasts
ending on 6918 for each preparation. That
covers the sixteen residues of the normal
walking adder when facing and movement agree.
Use the same B-only 6933 correction and E479
suffix. Compare two one-off controls on E479
with 6891–6899 B retained or 6902 B retained.
Allow 34 changed movies and 11,000 native
advances in this amendment. Track the first
wall stop, reverse, later side correction,
6944 support and 6948 camera hold. Use the
original downstream verification allowance.
One original-start diagnostic may preserve
the verified additional sixteenth at contact
if it disappears before the lower footing.

## Results

Twelve distinct X799.875 contact phases from
E570 are outside the 56 earlier contact states.
All 24 continued movies gain **1/16 pixel** on
6933 after the extra east correction. Left is
blocked on that row, and Left+B and B alone
give the same movement. The best changed
branch has force 92 after the reversal. E479
has force 236 and makes up the fraction during
the next acceleration.

| Checkpoint | E479 X | Best changed X | Changed gap |
| --- | ---: | ---: | ---: |
| Later brick correction, 6933 | 800.8125 | 800.875 | 120 |
| Dry lower-brick floor, 6944 | 807.8125 | 807.4375 | 127 |
| Last held update, 6948 | 813.4375 | 812.875 | 132 |
| Running-cap checkpoint, 6964 | 848.3125 | 847.3125 | 132 |

The horizontal recurrence matches 480 actual
floor-to-cap updates. Across the 12 dry floor
phases, 22,830 movement checks cover the
four remaining held updates with every effective
ordinary grounded no-jump mask and nonnegative
movement. The greatest projected value is
**X812.875** at held 6948, **2/16 pixel short**
of the integer X813 needed for gap 133 with
camera X680. This excludes a gap-133 continuation
from these exact dry roots under those bounds.

All 32 timer-expired paths hold raw 40 through
6899 and reach the walking jump with raw 24 and
right facing. At 6919 the E479-derived cases
reach X785.5, one sixteenth ahead of E479.
On 6920, all 32 take the west-side stop at
Y56, camera X675 and timer 16. E479 reaches
its stop on 6924 at Y53 and camera X680.
The earlier clip gives the best timer-expired
case only X788.375 at its 6944 floor contact.
Adding B on the launch row leaves that setup
on the earlier side contact. Keeping the older
running timer through 6900 produces raw 26
on 6901 and hits the same side earlier on 6915.

The two batches compare 58 changed movies and
use 18,548 native advances. Original-start
FCEUX matches all 78 full RAM samples through
6964 for the X800.875 correction witness.
The diagnostic movie and its original-start trace
are under ignored `local/experiments/E571/`.
No tested route gains a dry landing, shore,
source-entry update or frame rule.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E571-four-two-sparse-crest-later-handoff
python3 -B "$experiment/handoff.py" | diff -u "$experiment/evidence.json" -
```
