# E477 · Recheck the first stacked-brick takeoff and eastward handoff

R000 is the full-run reference. The correct 47/0 source needs to
latch on 7160, the World 8 pipe on 7710 and playable 8-1 on 7912.
Original-start FCEUX and the calibrated displayed axe decide the
full-run score. E461's fast running route holds X812.75 at camera
X681 on 6938, four sixteenths below the required integer gap.

E329's precontact geometry covers camera X680, and E461 compares
all running hold lengths at X681 for the fixed 6899 launch and
consecutive inward feet. E458 first varies directions on 6909.
At the original X681 contact, both facing and the last grounded
motion may therefore be inherited from its verified coast roots.
Change the takeoff preparation before the jump, and compare the
neighboring running launch one update later. A useful extra force
phase or an earlier grounded recovery must survive the inward
feet and account for any difference in the hold date.

## Bounds

1. Authenticate the E179/E218 terrain, all 64 measured E218 coast
   roots at X748.0625/Y112 on 6896, and the original-start E458
   and E461 controls. Check three ordinary jump speed classes
   and continuous A holds 1–32 from all takeoff dates 6897–6903.
   Grant all forward displacement of 0–40 sixteenths per update
   on the Y112 shelf. Use the ordinary running or walking cap
   before first contact after takeoff. At camera
   X680–682, record the first west reset from deep feet or the
   upper brick's right-side probe. Consider descending ordinary
   approaches with no prior solid contact and distinguish an
   uninterrupted inward-foot path from an earlier side sample.
   Grant extra east corrections when evaluating geometry. Keep
   the relaxed arithmetic separate from controller reachability.
   Limit the geometry comparison to four million position tests.
2. From the 64 real roots, enumerate the complete effective
   directional and B inputs on the ground and in the dry air
   for fixed A11 running jumps on 6899 and 6900. Require an
   ordinary descending first deep-foot reset at camera X681
   on 6915 or 6916 respectively, with incoming X at least
   X793.75. The ordered motion/terrain model must reproduce
   the corresponding archived control where samples overlap.
   Score all retained exact contact states through the actual
   ordered inward feet, upper-side checks, first grounded Y112
   support and the final held frame. Give this model ten million
   ordinary checks and up to 200,000 live states per layer.
   Use backward clear-position reach and favorable two-unit
   speed changes to prune states that cannot enter the contact
   window. During dry air, merge RunningSpeed values with the
   same zero/nonzero status and ignore the unused running timer,
   which expires before the first reset. Keep a real input
   recipe for each retained state. Compare equivalent states
   with E458's measured and modeled openings.
   For poses tying X812.75 at raw 24 on the last held update,
   also replay E461's next five grounded Right+B updates in
   the movement model. Verify the five pinned control updates,
   including the camera. Compare each tied force/facing with
   the pinned endpoint at the same elapsed update after release.
3. For a new held lead, last-held gap at least 132, or a new
   motion phase that ties the held position and projects ahead
   of its matched control, replay at most four exported FM2s
   through bridge on 6982 and shore on 7055. Compare actual
   X911.625 or farther, raw 40 and at least 132 camera pixels.
   A joint pass earns the measured E463 vine and pipe continuation,
   followed by original-start timing if the correct source
   qualifies. Keep both controller ports, opposite directions
   and FM2 command fields. Write bulk output under ignored
   `local/experiments/E477/`.

## Results

The stock movement and contact order match 42 archived updates
through the E458 hold. The relaxed comparison evaluates 700,267
positions across 672 profiles. Every descending west reset at the
three cameras starts with a deep foot. With its raw-24 cap, the
earliest granted walking approach reaches the inward side on
6931 at camera X680. That is one update ahead of E183's observed
walking handoff. The new date is a geometric allowance from a
generous shelf position. The ordinary running profiles that reach
the left probe all hold A for 11 updates.

The exact comparison uses 5,264,408 stock horizontal and contact
checks. The widened 6899 opening reproduces all 344 E458 contact
states and adds 2,233 states. The 6900 opening supplies another
2,625 contact states on its different date, including 344
state-equivalent poses shifted one update later. The largest
retained layer contains 55,653 states.

| Running takeoff | First west reset | Retained first-foot states | Best last held update | X | Camera |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6899 | 6915 | 2,577 | 6938 | 812.75 | 681 |
| 6900 | 6916 | 2,625 | 6939 | 812.75 | 681 |

Both dates leave **4/16 pixel** to reach X813 while the camera is
held. The one-update-later launch keeps the same best held X at
raw 24, giving up one update of possible horizontal travel toward
the bridge. Neither date meets both required bridge conditions in
the optimistic movement comparison.

Each launch has 16 new held endpoint states tying X812.75 at
raw 24. Using Right+B for the five updates after release, the
best reaches X821.4375, tying E461 at the same elapsed update.
The strongest 6899 restart differs from the pinned held
control only in the stored RunningSpeed value, 39 versus 40.
The first Right+B update merges the tracked movement fields.
No new endpoint qualified for an original-start movie test.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E477-four-two-stacked-launch-prep
mkdir -p local/experiments/E477
python3 -B "$experiment/launch.py" | diff -u "$experiment/evidence.json" -
```
