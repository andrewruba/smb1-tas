# E591 · Start the ordinary 4-2 roof brake six updates earlier

R000 is the timing reference. E587 tested every measured
force at the same full-speed 7615 position. The 7659
right-pipe support still ties X937.75 and the 7660
support ties E579 at X935.5625. E587 bounds the ordinary
return from the latter support at X815.5 on 7710. A
controller can brake before 7615 and arrive at a different
joint position and speed while retaining the earlier turn.
Use the same force family six updates earlier to test that
possibility directly.

## Bounds

1. Authenticate E587's control and E408's complete
   controller preparation, original 7161 source, warp
   control 6 and loaded E025 room. Pin the same transfer
   through 7661. Replay all 64 force preparations in a
   single native batch ending on 7609, within 17,000
   advances. Require raw 40, camera X770, grounded Y32,
   X914.5625 and every four-aligned force phase. Verify
   the inherited E564 7631 turn in the ordered model.
2. Start the exact ground bitsets on 7609. Use every
   ordinary non-A ground effect and all four independent
   airborne directions. Compare first dry east run-off on
   7630–7633 with no new roof landing or east-wall turn.
   Require raw −24 at Y128. Qualifying support ceilings
   are X941.3125 on 7658, X937.75 on 7659, X935.5625
   on 7660 and X933.0625 on 7661. Allow 350 million
   represented ground moves and three million ground
   states, plus 24 million ordered air moves and 550,000
   air states per cohort. Report any incomplete layer.
3. At most one new westward fraction or earlier support
   earns an actual controller witness in original-start
   FCEUX. If it can improve the ordinary return, retune
   the same E579 approach and check the actual destination
   and playable 8-1. A qualifying frame-rule save needs
   the earlier playable timing and calibrated axe. Keep
   both ports, opposing directions and commands. Keep
   bulk traces under ignored local E591.

## Results

The earlier original-start control matches the E587
transfer through 7660. All 64 native preparations verify
X914.5625/Y32 at raw 40 on 7609, with the same movement
state except for force. The native batch uses **15,734**
advances. The measured force-28 start with E564's exact
inputs reproduces its 7659 support in the ordered model.

| Run-off | First support | Best X | Force states at best X |
| ---: | ---: | ---: | ---: |
| 7630 | 7658 | 941.3125 | 48 |
| 7631 | 7659 | 937.75 | 56 |
| 7632 | 7660 | 935.5625 | 64 |
| 7633 | 7661 | — | 0 |

All four comparisons complete. The bitsets represent
**814,782,420 ground moves**, and the ordered descent
takes **7,596,396** air moves. The largest layers hold
2,167,453 ground states and 137,540 air states. The
earlier brake admits every measured support line at the
same position. No route gains another sixteenth or meets
the later 7661 projection, so no new candidate qualifies
for return or full timing verification. E518 retains the
earliest verified World 8 entry on 7711.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E591-four-two-preturn-ground-brake
python3 -B "$experiment/preturn.py" --play | diff -u "$experiment/evidence.json" -
```
