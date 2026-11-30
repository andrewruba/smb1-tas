# E516 · Change the capped recovery after the first-strip head bump

R000 is the full-run reference. E487 finds the first successful
head bump from a running launch on 6904. E477 compares earlier
inward-foot openings, while E507 screens later falls after the
first-strip support. E512 reaches the earliest head column at
X792.4375 on 6914 and retains four different grounded phases
on 6926. The fastest has gap 123 and X1109.0625 on 7055.

The twelve native E512 A3 contacts all have raw 40 and Y76
on 6914. E512 holds Right+B from this contact to the lower
shelf. Stock `LRAir` skips `ImposeFriction` with no horizontal
direction, leaving raw speed unchanged. With Right+B, the
fractional force changes even at the capped speed. Coasting
can change when the small fractional carry occurs after the
second-strip stop while keeping the same X at first support.

## Bounds

1. Authenticate the pinned E512 original-start shore and all
   twelve no-side-stop A3 contact tapes. Require identical
   head X, Y and vertical descent through 6926, and check
   the loaded head tile, floor, sides, horizontal direction
   and camera. Compare all effective airborne masks that
   preserve the raw-40 step on every update 6915–6926. Keep
   an actual movie prefix for each resulting ground phase.
   Allow 50,000 modeled airborne moves. Compare one direct
   B-only coast after a verified contact in native playback
   through 6926 and match its entire modeled horizontal
   path. Require a valid dry shelf and the same camera.
2. Use E500’s exact fixed 6929 departure and west-side stop
   geometry for the resulting shelf states. Compare all
   effective no-A masks on 6927–6938 under the raw-40 cap.
   Follow its B-only, Left+Right+B, then running restart to
   the first dry floor. Use E496’s grounded comparison through
   6971 with at least gap 123. Allow 35 million moves total
   and 250,000 states per layer. Record distinct forces,
   furthest held position and earliest cap separately.
3. A new modeled full-speed fraction, or one extra held camera
   pixel at comparable pace, earns at most two leader prefixes.
   With each, try A15/A17 on 6972–6974 and, if it preserves
   the E512 fast line, the verified A17 on 6972 with a one-row
   release on 6980 and A18 on 6998. Allow up to 14 changed
   tapes and 9,600 advances through 7059. Verify the best new
   live shore from original start. A plant-free wider gain can
   then earn a separate source timing window.

Preserve both controller ports, simultaneous directions and
FM2 commands. Keep only compact results and a qualifying
movie here. Put bulk outputs under ignored `local/experiments/E516/`.

### Check a higher head contact with an A release and re-press

At the actual running-class 6904 launch, the stock A release
sets the falling force once Mario has moved one vertical pixel.
The airborne code does not reload the initial rising force on
a re-press. Enumerate all 1,024 A masks through the 6914 head
check while keeping E512's horizontal line. Validate the dry
vertical recurrence against the route and actual first landing.
Reject any earlier side contact and score the head at Y72–77,
the band that can avoid the same-update side stop. Apply the
actual zero-vertical-speed bump and preserve its fractions.
Allow at most 30,000 vertical checks. A predicted 6925 or
earlier dry landing warrants one separate native and original-start
check against the exact A schedule.

If the combined comparison improves the held X by at least
1/16 and ties at cap, recover its exact four grounded inputs from
the states at camera X739. Use at most one million additional
checks and replay that prefix through 6971 after the fixed
air restart.
Allow one changed movie and 7,200 native advances. Pin it from
original start if the held lead is real, and record whether it
survives at cap. This diagnostic ends before the lift.

## Results

All 144 archived descent updates match the horizontal model.
The 3,648 modeled air moves give 54 distinct fractional forces
with the same X822.4375, floor and native raw speed on 6926.
The direct B-only coast confirms the force can stay at 244
instead of falling to 84 while X and camera remain identical.

The combined second-strip preparation and floor comparison uses
10,884,135 moves, including 3,072 distinct derived 6949 floor
phases. The largest gap at cap remains 123. Its top position
ties E512 at X899.0625/raw 40 on 6971. No cap result qualifies
for a lift replay.

The farthest held position grows by **1/16 pixel**. The
[original-start replay](candidates/held-sixteenth.fm2)
coasts out of the first head bump to a different fractional
force, reaches the same X850.9375 side stop with force 252,
and reaches **X862.25/raw 24 on 6953** after Left+Right+B on
6950–6952 and Right+B on 6953. This ties camera gap 123.
Its fast fixed restart reaches X898.25/raw 40 on 6971,
13/16 behind E512. FCEUX matches all 76 native samples.

All 1,024 A masks around the same supported 6904 launch
use 13,632 exact vertical checks. Of these, 128 give the
Y76 head bump and 6926 support, while 64 give Y74 and 6927.
The remaining masks either meet an earlier side probe or miss
the no-side-stop bump height. No earlier shelf support, wider
cap gap or earlier source timing is established.

[Compact evidence](evidence.json) · [Result rows](results.csv)

The comparison uses the ignored `local/experiments/E512/approach`
and `local/experiments/E512/fceux-faster-shore` archives.

```sh
set -o pipefail
experiment=experiments/E516-four-two-capped-head-recovery
python3 -B "$experiment/coast.py" | diff -u "$experiment/evidence.json" -
```
