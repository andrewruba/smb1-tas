# E499 · Measure what an extra fraction buys at the 4-2 source foot

R000 is the timing reference. E495 verifies a plant-free,
gap-122 running line. E498 gives a real camera-held deep foot
and east correction, but its relaxed horizontal terminal bound
is 9/16 pixel short from X1332.4375 on 7145. An extra sixteenth
on 7144 would bring the running line to the right-side probe's
first column at X1331. These arithmetic thresholds omit
vertical return and ordered foot/side resolution. Determine
which position gains would still need a different setup.

## Bounds

1. Authenticate the E494 native duration and rehop archives,
   E495's original-start plant-free approach, and E498's
   original-start deep-foot rehop. Read verified `X_Physics`,
   `JumpSwimSub`, `DoFootCheck`, `ImpedePlayerMove`, and
   `ScrollHandler`. Retain each distinct ordinary small-Mario
   cap state at 7142, at gap 122 with no side hold and destination
   47/0. Confirm the loaded source metatiles and audit ordered
   model transitions against actual approach and rehop samples.
2. Advance the actual states with E351's ordered dry collision
   and permissive horizontal and vertical controls through
   7160. A terminal mouth requires camera X1216 or earlier
   and both source foot metatiles before a side correction.
   Grant independent A effects and horizontal changes, ordinary
   raw cap, low-speed skid and walking clamps and E450's
   optimistic preterminal free correction bound. Track earliest
   corrections and closest shallow source pose. Exclude nearby
   actor or platform motion from this dry model and verify the
   observed plant-free actor clearance separately.
3. Compare the same measured vertical launch phases with
   +1/16, +9/16 and +17/16 horizontal position at 7142, shifting
   the whole camera to preserve a gap of 122. These offsets are
   hypothetical controls for deciding which verified upstream
   improvements are worth carrying. They are not emulator game
   states or changed movie inputs. Allow up to 12 million
   ordered transitions per comparison and report any cutoff.
4. A pass from an actual origin earns a targeted legal input
   replay from power-on and a Down test through the correct
   47/0 room by the 7160 source latch, World 8 pipe by 7710,
   playable 8-1 by 7912 and calibrated displayed axe. Preserve
   simultaneous directions, controller 2 and movie commands.
   Keep bulk output in ignored `local/experiments/E499/`.

## Results

The two original-start FCEUX controls match 33 dry movement,
camera and ordered collision updates, including E498's east
and west corrections. Neither has an active actor between
X1300 and X1400 during the comparison. The E494 archives
provide 87 capped samples on 7142. Including E495, these
reduce to 47 ordinary movement and vertical origins.

| Starting gain | Ordered moves | Earliest allowed west correction | Best shallow X at safe camera |
| ---: | ---: | ---: | ---: |
| 0 | 1,833,732 | 7145 | 1338.9375 |
| 1/16 | 1,814,111 | 7144 | 1338.9375 |
| 9/16 | 1,643,302 | 7144 | 1338.9375 |
| 17/16 | 1,609,940 | 7144 | 1338.9375 |

All four comparisons finish with zero ordered mouth poses
through 7160. The extra sixteenth exposes the earlier side
probe in the model. The earlier correction fails to carry to
a shallow mouth with the measured vertical phases. This
narrows what E498's 9/16 position-only allowance can buy.
No changed movie qualified from the ordered comparison.

[Compact evidence](evidence.json)

```sh
set -o pipefail
python3 -B experiments/E499-four-two-source-fractional-reserve/reserve.py \
  | diff -u experiments/E499-four-two-source-fractional-reserve/evidence.json -
```
