# E534 · Prepare the 4-2 lip brake three updates earlier

Use R000 for timing and the E278/E471 ordinary warp-room
fall that leaves the roof on 7630 and supports on the right
pipe at X941.3125/Y128 on 7658, raw −24. The E475 exact
profile varies all inputs from its inherited 7620 checkpoint
and ties that position. Changing steering before 7620 could
change X, the fractional friction and facing together. The
same prefix may also admit a useful release one update earlier.

E486 requires a 7657 right support at X940.5 or less, or a
7658 support at X938 or less, even with favorable grounded
restart phases. The physical comparison scores an actual
matched small gain separately. The existing verified 7711
World 8 latch would need to advance to 7710.

## Bounds

- Authenticate the exact E278 movie, its complete native
  archive and a fresh original-start FCEUX replay across
  7617–7658. Check the same 7161 intended source prefix,
  fixed camera X770, warp control 6 and the loaded E145
  east lip, shaft and first right pipe. Confirm the stock
  feet and side order and all supported and airborne
  updates of the E278 control.
- From the actual frame-7617 state, compare all distinct
  stock non-A ground effects and a first ordinary east
  release on 7629 or 7630. No jump or prior reland. Then
  compare the four independent airborne horizontal masks
  through first Y128 support, excluding the independently
  bounded east-wall route. Require raw −24 at the stop and
  compare X to the pinned X944.0625 on 7657 and X941.3125
  on 7658. Keep exact X, force, facing, both direction
  combinations, and ordered collision bits. A reverse
  position and speed grant may prune impossible first releases
  and must retain the inherited 7630 control. Allow eight
  million ordered advances and 220,000 exact states per layer
  per release date. Report any interruption.
- Replay at most two improved controller paths through
  first right-pipe support from power-on in pinned FCEUX.
  Keep both ports, simultaneous directions and commands.
  An actual new support that reaches its E486 cutoff earns
  a dedicated 7710 Down, 7912 playable and calibrated
  displayed-axe check. Store bulk output in ignored local
  E534.

### Compare new landing phases with the fixed return

The earlier branch adds six frame-7658 force residues at
the same X and raw speed. Apply the unchanged pinned E471
coast-two controller suffix to each exact new motion state.
Check both the 7710 position and the inherited 7712 Down,
with no post-support controller search. Allow at most 350
ordered suffix updates; pin one new phase from the original
start through 7940. Keep a new phase only if it accepts the
inherited correct World 8 entry. Verify 8-1 timing independently.

## Results

Original-start FCEUX matches all 42 native control samples.
The earlier branch retains 70 and 95 exact positions and
motion states at the previously fixed 7620 checkpoint. The
7629 cohort exhausts all **3,957,640** checks without a
7657 right-pipe support at or west of X944.0625 at raw −24.
The 7630 cohort completes **6,941,636** checks. Its 12
surviving supports all land at **X941.3125/Y128 on 7658**
at raw −24. Their force residues include all six from E475
plus **8, 72, 104, 168, 200 and 232**.

The [retained force-8 movie](candidates/new-right-pipe-force-8.fm2)
uses Left+Right+Down+B on 7619 and 7620. It gives up 2/16
pixel of eastward progress by 7620, then still leaves the
roof at X957 on 7630 at raw +14 and facing 3. Its stored
force at release is 72 in place of the E278 control's 92.
It reaches the same right-pipe footing with force 8.

With the whole E471 suffix unchanged after support, force
8 carries **1/16 pixel** farther west on 7710. Three of
the six new forces accept the inherited Down on 7712.
Force 8 reaches X816.25 on 7710, matching E486's
favorable ceiling for the 7658 support. The incumbent
reaches X815.1875 on 7710, and the early World 8 mouth
ends at X812.9375.

| Verified checkpoint | E471 | E534 |
| --- | ---: | ---: |
| Right-pipe force on 7658 | 28 | 8 |
| X on 7710 | 816.3125 | 816.25 |
| World 8 latch | 7712 | 7712 |
| Playable 8-1 | 7933 | 7933 |

Pinned FCEUX agrees with 95 modeled movement updates from
the branch through the World 8 latch, then verifies playable
8-1 on 7933. The gain belongs to the earlier right-pipe
route. The best World 8 latch remains 7711.

[Compact evidence](evidence.json)

```sh
set -o pipefail
experiment=experiments/E534-four-two-earlier-e278-lip-brake
python3 -B "$experiment/brake.py" --play | diff -u "$experiment/evidence.json" -
```
