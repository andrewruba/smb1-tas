# E461 · Carry the first stacked-brick hold through the camera release

Use R000 for full-run timing and E458's pinned running
[stacked-brick movie](../E458-four-two-stacked-strip-contact-phase/candidates/refined-stacked-strip.fm2)
for local movement. At X812.75 and camera X681 on 6938, it needs
four more sixteenths before the side timer expires. It reaches
X914.375 at raw 40 on 6982, with 131 integer camera pixels. The
ordinary source route needs X911.625 at raw 40 and 132 pixels.

E458's first west reset already uses the greatest incoming X
fraction at camera X681. The first inward foot needs a negative
raw update to change moving direction, spending at least one
sixteenth. The dry A11 path reaches X800.875 on the second
left-side correction. It may be possible to use another rising
duration for a stronger foot-to-side transition. Independently,
on the final held update E458 presses Right without B while
facing both ways. The same Right with B selects 456 friction
units instead of 416, and can leave 40 more force units for
the unheld acceleration without costing position. E458 ranks
held poses before replay and does not compare those controller
tails at the release.

## Bounds

1. Authenticate the pinned E458 original-start tape and E329
   terrain. In the same grounded 6899 running jump, compare the
   distinct continuous A profiles from one through 32 updates.
   Use camera X681 and grant every X793 fraction at the first
   descending west foot. Compare sixteenths over the first
   inward feet and the X798 left-side handoff. Limit this
   geometry check to 2,048 first-foot states. This grants more
   opening states than a real controller can necessarily reach,
   and covers only consecutive foot corrections and one
   uninterrupted hold.
2. From the pinned E458 lower-brick support on 6934, vary up
   to two controller rows on 6935–6941. On held rows compare
   all effective horizontal/B input classes while preserving
   the A release, plus neutral Down and Down+Right+B to check
   filtering. After the hold, compare Right with and without B,
   Left+B and Left+Right+B. Keep the inherited A on 6944 and
   the remainder of both controller ports and FM2 commands.
   Compare at most 850 native histories and 48,000 advances
   through 6982, with the shared prefix and a restored E458
   control. Score actual X at the hold and the bridge. Prefer
   additional held X. Break held ties by 6982 X, raw speed and
   camera gap, recording the exact changed rows.
3. Replay the best actual fraction gain and its unchanged E458
   comparison from power-on in pinned FCEUX. Bank a bridge X
   gain only if raw 40 and camera separation are at least as
   good as E458. If the actual bridge reaches 132 pixels at
   pace, test correct 47/0 by 7160, World 8 pipe by 7710,
   playable 8-1 by 7912 and calibrated displayed-axe timing.
4. For a verified bridge gain, replay both inherited input
   tails from power-on through 7055. Compare the first live
   lift support and far-shore support, and measure the
   sixteenths lead while both are live in 4-2. Use exactly the
   same movies and one additional original-start run each.

Keep bulk output under ignored `local/experiments/E461/`.

## Results

The vertical comparison covers 32 distinct running profiles and
1,216 granted first-foot states through 6945. Only the inherited
11-update A hold can reach the first left-side probe after the
consecutive inward feet. Its best pre-side X is X798.875.
The two closest other profiles hold A for 10 or 12 updates and
fall **18/16 pixel short** of X798. This closes the release-length
comparison for the fixed 6899 launch, X681 opening and consecutive
correction pattern.

The native comparison completes 618 changed histories in 36,694
advances, including one restored control. All 11 sampled control
observations match pinned E458. The best held X is still X812.75 on
6938. Adding only B that frame gives force 180 instead of 140 at the
same held X, then gains 2/16 pixel by the bridge in native playback.

The [retained FM2](candidates/release-force.fm2) adds only **Left on
6938**, so Mario presses Left+Right without B on the last held
update. X, raw speed, and force all tie E458 on that update while
facing stays 3. The inherited Right+B on 6939 then uses the doubled
running friction. Raw speed rises to 26 instead of 25, producing
the first **1/16-pixel** lead. Running cap arrives on **6955**,
one update earlier. Twenty-three changed histories gain X at the
bridge while retaining its camera separation and raw speed.

| Checkpoint | E458 X | Changed X | Integer gap |
| --- | ---: | ---: | ---: |
| Final hold, 6938 | 812.75 | 812.75 | 131 |
| First unheld update, 6939 | 814.3125 | 814.375 | 131 |
| Bridge at raw 40, 6982 | 914.375 | 915.3125 | 131 |
| Far shore at raw 40, 7055 | 1096.875 | 1097.8125 | 131 |

FCEUX 2.8.0 reproduces both 49-sample bridge traces from power-on.
The two longer original-start traces reproduce the entire shared
window. Both reach lift support on 6991 and far-shore ground on
7020. The **15/16-pixel** lead persists on all 74 live samples
from the bridge through 7055. The release still needs four
sixteenths at the held boundary. The bridge keeps 131 camera pixels,
one short of the source-route gate. No later pipe or finish timing
was measured for these inputs.

[Compact evidence](evidence.json) · [Result rows](results.csv)

Use a fresh ignored local experiment directory to reproduce the
controller trials. With those local receipts available, the last
command regenerates the compact evidence.

```sh
set -o pipefail
experiment=experiments/E461-four-two-stacked-strip-release-phase
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
python3 -B "$experiment/release.py" native
python3 -B "$experiment/release.py" pin
python3 -B "$experiment/release.py" carry
python3 -B "$experiment/release.py" report | diff -u "$experiment/evidence.json" -
```
