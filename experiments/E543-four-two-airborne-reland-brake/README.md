# E543 · Brake through the airborne 4-2 roof reland

Use R000 for timing. E538's independent grounded route
reaches the right pipe on 7656 at X948.6875, raw −24. Its
optimistic return is 4.25 pixels short of the 7710 mouth.
E315's short-hop movie is airborne at the same cap-line X
on 7617 and first relands on the roof on 7625 with stored
vertical fraction 144. Its 7627 release reaches the right
pipe on 7655 at X954.375 and raw −24. Earlier flight inputs
could change the horizontal phase entering that measured
reland or retain a better speed for a 7628 run-off.

## Bounds

- Authenticate both pinned E315 and E538 originals, the
  intended 7161 source, camera X770/warp control 6, and
  the stock loaded roof and right pipe. Match the E315 hop
  and ordinary fall through its first right-pipe support.
  Confirm that the E315 7617 source is still airborne.
- Starting there, test every distinct air direction on
  7618–7625 while retaining the inherited released A and
  holding B. Require the first ordinary Y32 reland on
  7625 without a side reset. Test all effective ordinary
  non-A ground inputs after that reland through first
  dry releases on 7627 and 7628. Then test all four
  airborne directions through first Y128 right support
  at raw −24, excluding the independently bounded
  east wall. Require X954.375 or less on 7655, or
  X948.6875 or less on 7656. Use the verified ordered
  model and up to eight million checks and 220,000
  states per layer for each release date. Score the
  7710 projection independently.
- Try at most two new controller paths and a restored
  control through 7656 in 8,000 native advances. Prefer
  a support saving at least one sixteenth. If the westmost
  support ties, verify a distinct matched landing force
  or the closest new release as a diagnostic. Replay one
  useful result from the original start in pinned FCEUX.
  A projected earlier route needs actual World 8 Down by
  7710, playable 8-1 on 7912 and the calibrated displayed
  axe. Preserve both ports, commands and opposing
  directions. Keep bulk output under ignored local E543.

### Carry the quarter pixel past the support

The selected landing is 4/16 pixel west of the E315
control at the same date and raw speed. Apply one shared
post-support direct return to both measured landings.
Use Left+B everywhere, with a single A16 or A17 starting
on 7671–7674. Score actual left-pipe support, position on
7710 and a dedicated common Down on the first update
when both tested paths can enter the correct mouth.
Allow 16 ordinary modeled trajectories and 1,200 updates.
Pin the chosen pair through 7722. The shared suffix test
checks carry of the early gain while avoiding a separate
right-pipe restart or return optimization.

## Results

The pinned controls and loaded terrain reproduce all 39
E315 movement updates. The air comparison takes 1,620
checks and reaches 280 real 7625 reland states. The 7627
cohort completes 407,600 ordered moves and gives five
7655 supports at or west of the E315 position. The 7628
cohort completes 274,288 moves and yields no 7656
support at or west of E538's X948.6875.

The [retained movie](candidates/earlier-air-reland.fm2)
moves the two airborne Left+B inputs on 7624–7625 to
7622–7623. The stock motion at the 7625 roof reland agrees
with E315 except that Mario is **4/16 pixel farther west**.
Both paths leave the roof on 7627 at raw +22 and land on
7655 at raw −24, force 248. The new native trial and its
restored control take 7,734 updates. All 40 native samples
of the selected earlier preparation match original-start
FCEUX. With favorable acceleration the new support projects
X820.125 on 7710. E538's projection is X817.1875.

The shared-suffix check uses 978 ordered moves and finds
six controller schedules with a common correct Down.
The retained schedule uses Left+B and one fresh A16 on
7671. With that identical suffix the gain survives
through the 7710 checkpoint and the correct World 8 latch.

| Verified checkpoint | E315 with shared suffix | E543 with shared suffix |
| --- | ---: | ---: |
| Y32 roof reland X on 7625 | 954.375 | 954.125 |
| Right-pipe support X on 7655 | 954.375 | 954.125 |
| X on 7710 | 824.875 | 824.625 |
| X at World 8 latch on 7715 | 812.4375 | 812.1875 |

Both power-on FCEUX replays match 60 ordered moves through
the latch. The selected comparison's initial display
backend timed out before producing any samples. The
offscreen retry completes with the pinned emulator.
The quarter pixel belongs to the 7655 route. It saves no
World 8 entry update or frame rule.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E543-four-two-airborne-reland-brake
python3 -B "$experiment/reland.py" --play | diff -u "$experiment/evidence.json" -
```
