# E568 · Jump directly from the Y96 stair to the main roof

R000 is the timing reference. E564 and E122 retain the
7161 intended source, become playable in the room on
7236 and reach the main roof lock on 7596 at X882.0625.
On 7523 both are running at X699.5625/Y96. The inherited
gap jump lands on Y48 on 7540 and its next jump reaches
the main Y32 roof on 7560.

E310's short staircase uses multiple contacts. E513 starts
its long jumps on Y64 and E524 starts on Y48. From the
actual later Y96 footing, a longer A can clear both
intermediate stairs and establish a different measured
Y32 state. A renewed A on 7560–7567 is after E310's
early 7547–7559 reland cohort and before its 7568–7585
airborne turns and E513's late first-support rehops.

## Bounds

1. Authenticate the original-start E564/E122 movies and
   the intended source and room. Verify actual Y96 footing
   on 7523, head and side clearance and loaded terrain.
   Compare A4–32 on 7524 or 7525 with Right+B otherwise.
   Also compare the 7525 launch with the inherited Left on
   7524 if it retains cap. Allow 87 schedules and 15,000
   native advances through 7596. Keep actual first roof
   footing at original cap pace, both vertical fractions
   and the real warp lock.
2. From up to three different useful direct roof standings,
   compare fresh A on 7560–7567 only where grounded and
   released. Use A2/A3/A4/A6/A8/A10/A12/A16 and Right+B
   otherwise. Prefer observed first roof dates and fractions
   that differ from the inherited route. Allow 192 changed
   tapes and 24,000 native advances through 7596. Compare
   actual first relands to the earlier staircase jump and
   check whether new motion or vertical phase survives at
   camera X770 and warp control 6.
3. Keep at most eight distinct cap-paced lock states across
   both rounds. Follow E564's unedited controls from 7597
   through 7940 in up to 13,000 advances. Measure the first
   real east roof departure, next pipe footing and actual
   World 8 and playable 8-1. A useful earlier or distinct
   carried footing earns one power-on pinned FCEUX tape.
   Scores require World 8 by 7710, playable 8-1 on 7912
   and an earlier calibrated displayed axe.

Preserve both controllers, commands and both simultaneous
directions. Keep exhaustive output under ignored E568.

### Match the inherited return on the direct A32 arrival

If the initial suffixes all fail, use the actual A32 on
7525 after the inherited Left. It reached the first Y32
roof with stored Y carry 64 and lock force 176. On its
early airborne rows Mario faces left while moving east
at raw 40. Releasing Right while preserving A and B omits
456 force units per update. Three consecutive verified
omissions should move lock force 176 to 88 at the same
X, matching E564's horizontal turn. Compare two, three
and four omitted Rights with the unchanged suffix and
at most 9,700 advances through 7940. Check both actual
roof phases, 7631 departure, right-pipe support and the
full room timing. Use the same single original-start
replay allowance for any useful distinct continuation.

## Results

The 87 direct trials give **59 full-pace main-roof
arrivals** on 7546–7565. A14 on 7524 reaches Y32 at
X757.0625 on 7546. The later A32 from the same Y96 stair
uses no intervening Y48 or Y64 support and reaches Y32
at X804.5625 on 7565. The 144 stock rehop tapes preserve
cap and the real warp lock. Of these, 50 are still
airborne at lock. The eight selected fixed returns
produce no intended World 8 latch.

The late direct jump can carry the winning brake. Keep
Left on 7524, start A32 on 7525 and clear Right while
retaining A+B on **7526–7528**. That gives force 88
instead of 176 at the unchanged lock on 7596, matching
E564's horizontal movement tuple. The Y carry is 64
in place of 248. The two neighboring force settings
with two and four omitted Rights miss the fixed return.

| Observation | Measured phase-matched route |
| --- | --- |
| First main-roof support | 7565, X804.5625/Y32 |
| Warp lock | 7596, X882.0625, camera X770, force 88 |
| Roof departure | 7631, X957.0 |
| First right-pipe support | 7659, X937.75/Y128 |
| Position at the 7710 gate | X815.1875/Y125 |
| World 8 latch | 7711 |
| Playable 8-1 | 7933 |

The [retained movie](candidates/y96-roof.fm2) preserves
the 7161 source and 7236 room. Original-start FCEUX
matches all 418 native observations through 7940.
The four native comparisons run 242 tapes and 53,502
advances including controls. The distinct Y32 arrival
and horizontal phase carry the existing timing. No
earlier frame rule is saved.

```sh
set -o pipefail
experiment=experiments/E568-four-two-y96-direct-roof
python3 -B "$experiment/stair.py" --pin | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/stair.py" --csv | diff -u "$experiment/results.csv" -
```

[Evidence](evidence.json) · [Stair and rehop rows](results.csv)
