# E610 · Begin the 4-2 roof turn earlier at camera X769

Use R000 for timing. E605 verifies a full-speed early
stair approach with X881.875, camera X769 and warp
control 6 on 7596. The camera stays there through the
first right-pipe support. E595's original-start tests
require camera X770 and X882 or farther east at the
same date. E605 matches the usual brake on 7615 with
X929.375, then keeps that later brake fixed while
changing one corner input. Its best pinned Y128
support is 7660 at X936.75 and raw −24.

The stock warp object enables the same warp numbers
and freezes the loaded scroll column. The feet still
sample the absolute pipe tiles, and `HandlePipeEntry`
uses the player's X byte to select the destination.
An earlier brake could offset the small position
change at the roof side while preserving the distinct
X769 room state.

## Bounds

1. Authenticate E605's original-start trace and
   verify the 7161 source, 7236 room, actual 7596
   warp control, and the roof at 7609, six updates
   before the E605 turn preparation. Match every
   ordered move through its first support. Compare
   the relevant solid tiles from E564 and E605 and
   verify the camera and foot-probe prerequisites.
2. From the single actual 7609 state, compare all
   effective non-A ground inputs and all four air
   directions through first dry east departure on
   7629–7632. Exclude a renewed roof landing and the
   separately bounded east wall. Use exact movement
   and position bitsets and the verified favorable
   prune. Require first Y128 support at raw −24 at
   the following comparison X or farther west.

   | Delay | First support | Comparison X |
   | --- | ---: | ---: |
   | 7629 departure | 7657 | 944.0625 |
   | 7630 departure | 7658 | 941.3125 |
   | 7631 departure | 7659 | 937.75 |
   | 7632 departure | 7660 | 936.75 |

   Keep E605's actual 7660 tape in the admitted
   states as a control. Allow up to 350 million
   represented ground moves, 2 million ground
   states, 12 million ordered air moves and 350,000
   air states per comparison. Report incomplete
   comparisons and distinct landing forces.
3. A fraction west of E605 or a comparable earlier
   support earns at most two recovered native tapes.
   Prefer the strongest 7710 projection and a
   support that can inherit E564's 7659 or E579's
   7660 return. Where a comparable earlier support
   exists, keep one matching input phase if possible
   and use the corresponding verified return inputs.
   Compare the real Down and playable 8-1 in native
   playback through 7940 within 10,000 advances.
   Verify one selected outcome in FCEUX from
   original start. A 7710 World 8 candidate needs
   the actual 7912 playable split and calibrated
   displayed axe. Preserve both ports, commands
   and simultaneous directions. Keep bulk work
   ignored under E610.

## Results

E605 locks the room at camera X769 on 7596 from
X881.875 at raw +40. E564 locks at camera X770 on the
same update from X882.0625. Both load the same measured
roof geometry and the same World 8 foot tiles at X800
and X816. The comparison checks 318 roof probe pairs
and matches 65 consecutive original-start movements
from the X769 lock through 7661. The earlier-turn start
on 7609 is X914.375/Y32 at raw +40 and force 180.

| Dry departure | First Y128 support | Best X at raw −24 | Forces at best X | Favorable X on 7710 |
| ---: | ---: | ---: | ---: | ---: |
| 7629 | 7657 | — | 0 | — |
| 7630 | 7658 | 941.3125 | 30 | 814.8125 |
| 7631 | 7659 | — | 0 | — |
| 7632 | 7660 | 935.75 | 16 | 814.25 |

All four comparisons finish within their bounds.
Together they represent 285,963,915 ground moves and
8,976,328 ordered air moves. The 7632 arm admits the
original E605 trajectory throughout. The recovered
7632 turn moves the Left input from 7618 to 7622 and
adds Left on 7640 and 7658–7659. It reaches the same X958/Y52
roof-side sample on 7641 with raw −5 instead of −4.
It lands **16/16 pixel west of E605** on 7660. E579's
best X770 landing on that update remains 3/16 farther
west. The 7658 arm matches E471's X, raw speed and
force 28 at first footing. E595's X770 screen also
reached X937.75 on 7659. The X769 states do not meet
that arm's threshold within the tested bounds.

The native comparison uses 8,933 advances. Both
returns select World 8 on **7712** and enter playable
8-1 on **7933**. Original-start FCEUX matches all 332
native samples for the [selected 7660 route](candidates/x769-roof-return.fm2)
through 7940. Its X is 815.6875 on 7710. Even the
favorable bound is 21/16 pixel east of the X812.9375
gate on that update. This saves no frame rule.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
experiment=experiments/E610-four-two-x769-earlier-roof-turn
python3 -B "$experiment/turn_x769.py" --play | diff -u "$experiment/evidence.json" -
```
