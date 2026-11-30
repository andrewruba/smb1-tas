# E562 · Start the gap-132 pipe brake before landing

R000 is the timing reference. E558 enters 47/0 on 7167 from
E551's plant-free cap route and starts the intended room on 7242.
It first changes braking controls after the 7157 source support.
Test different actual tall-jump descents and begin the brake while
Mario is still airborne. A farther-east or lower-speed pose on
7166 matters if the same setup still permits a safe 7167 Down.
A real 7166 Down would save a second update on this branch.

In stock `PlayerCtrlRoutine`, horizontal physics and scroll
precede background collision. `LandPlyr` accepts shallow falling
feet, then `HandlePipeEntry` checks Down and both pipe tiles.
Grounded Down with a horizontal direction nulls both effective
directions. Airborne Down can retain horizontal steering. Test
the change using the already verified ordered foot and side probes.

## Bounds

1. Authenticate both E551's actual unbraked moving-lift approach
   and E558's pinned entry. Keep the E551 near-pipe jump. Try a
   fresh tall-pipe A on 7107–7110, with holds of 14–31 updates
   and Right+B outside the jump. Compare at most 72 changed
   histories through 7159 and 13,000 native advances. Require
   restored control agreement, no active actor near the source,
   unimpeded cap position, camera gap 132 and 47/0. Deduplicate
   measured 7150 movement and vertical states, keeping up to 24
   descents that reach Y128 support by 7159 at raw 40.
2. Compare all distinct ordinary non-A horizontal and B inputs
   through 7167, including independent Down and airborne Down
   with horizontal direction. Hold the measured terrain and dry
   gravity and resolve feet before sides. Exclude paths with
   side interference, deep corrections, reversed X motion or
   loss of safe camera. Prune only against the cap and the mouth.
   Verify the recurrence against the actual approaches and
   the E558 brake. Allow eight million movement checks and
   140,000 exact states per layer. Report any cutoff. Compare
   earliest safe entry and the pre-Down X and raw speed of
   continuable paths on 7166 with the actual E558 values.
3. Pin the strongest improved actual setup through 7248, from
   the original start and through the correct 47/0 descent.
   Preserve both controller ports, command bytes, and opposing
   inputs. Any project timing gain still needs World 8 by 7710,
   playable 8-1 by 7912 and a faster calibrated displayed axe.
   Keep bulk evidence under ignored local E562.

### Measure the remaining 7166 distance

If the real comparison ties 7167, make a separate pass with the
same actual inputs and a 7166 deadline. Only at the final Down,
grant up to 2.5 more pixels of X with the ordinary camera at
gap 132, then run the same horizontal update and ordered foot
check. Use another eight million checks and the same state limit.
Record the smallest useful hypothetical position gain separately
from all physical controller results.

## Results

The 72 tall-jump histories take 11,028 native updates. Thirteen
distinct plant-free descents hold the E551 cap line to the
source, including eight at source support on 7157, two on
7158, and three on 7159. The ordered calculation matches all
117 common updates from the selected native descents and 17
updates from the original-start E558 brake and approach.

The actual-position comparison completes **3,955,237** ordered
checks. It admits zero latches through 7166 and 456 eligible
state/input pairs on 7167. Its strongest preceding pose is
**X1348.0 at raw 17 on 7166**, tying E558. One such model starts
with the new 7107 A15 descent and brakes in the air on 7156–7157.
The alternate geometry and brake do not advance the known gate,
so the comparison has no new pinned candidate.

The separate terminal-position comparison uses **2,101,070**
checks. Its closest 7166 setup reaches X1346.1875 at raw 17
on the preceding update. Granting **29/16 pixel** would bring
that pose to X1348.0, allowing Down to reach X1348.9375 at
camera X1216 with zero whole-pixel movement. This is a target
for an earlier physical position gain on this branch. The
actual route still enters on 7167, and the project-best
correct entry remains 7161.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E562-four-two-gap132-air-brake
python3 -B "$experiment/air_brake.py" | diff -u "$experiment/evidence.json" -
```
