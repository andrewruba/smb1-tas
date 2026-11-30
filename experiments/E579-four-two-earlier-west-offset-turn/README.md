# E579 · Spend the measured west offsets earlier in the 4-2 turn

R000 is the displayed-axe reference. E518 currently reaches
the right pipe on 7659 and World 8 on 7711. E561 varies the
entire 7615–7631 ground turn from two pinned roots on the
usual cap line. E569 starts at 7627 from a one-sixteenth-west
line. That late start reaches a better 7660 support but
loses the usual 7659 landing. Earlier E564 tapes already
contain other small westward offsets on 7615. Test whether
using those real origins before 7627 keeps an earlier
right-pipe landing at a more westward X.

## Bounds

1. Authenticate the actual E564 tapes and the known
   E569 west-offset movie. Use the same 7161 source, small
   Mario, camera X770, warp control 6 and loaded E025
   terrain. Use these three 7615 raw-40 roots from E564's
   retained ground batch at the exact X and force shown.

   | Root | X | Horizontal force | Vertical fraction |
   | --- | ---: | ---: | ---: |
   | Usual control | 929.5625 | 12 | 248 |
   | West by 1/16 | 929.5 | 12 | 248 |
   | West by 4/16 | 929.3125 | 240 | 248 |

2. Compare first dry east run-off on 7631 or 7632 from
   all three roots and 7630 from the two west roots.
   Use E561's exact position bitsets for ordinary grounded
   non-A movement and all four airborne directions to the
   first Y128 right-pipe support. Exclude a second roof
   landing and the separately bounded east wall. Stop at
   7658/X941.3125, 7659/X937.75 or 7660/X936.1875 at raw
   −24, respectively. Compare support X and stored forces
   separately. Use the verified reverse pace allowance.
   Allow up to 32 million represented ground moves, one
   million ground states, 12 million ordered air moves and
   350,000 air states per cohort. Report any incomplete
   layer. Verify known physical controls remain represented
   on their corresponding lines.
3. One new better projected X, or at most one new same-date
   sixteenth at the right pipe, earns a real controller movie
   and original-start FCEUX verification. Prefer an advance
   near E518's 7659 support. If the new support has matching
   motion, compare with its fixed verified return, and if
   needed allow an E574-style retune from the measured
   support. Correct World 8 by 7710 needs playable 8-1
   on 7912 and calibrated earlier displayed axe. Preserve
   both ports, commands and opposing directions. Keep bulk
   data in ignored E579.

### Continue the more westward 7660 support

The strongest 7660 witness lands at X935.5625, 10/16
pixel west of E574. It is already at raw −24 on 7653.
Vary the number of Left holds on 7654–7660, keeping the
other recorded buttons and all measured X/Y movement.
Replay all eight force phases in a native batch within
8,000 advances. Apply the same E574 return horizon and
ordered controls through 7712 to each measured phase.
Allow 3.5 million movement checks and 170,000 states per
phase. Compare the actual left-pipe footing, gate X and
latch date, including an early grounded return if it ties
on X. Pin one leader in original-start FCEUX through
playable 8-1. Preserve the exact movie suffix after Down.
If the grounded leader comes within one sixteenth on 7711,
replace that update's input with Down in one more original-
start check through 7712. Keep the usual 7712 Down as a
control for a qualified subsequent latch.

## Roof turn results

All eight comparisons finish. The bitsets represent
**178,934,760 ground moves** and the ordered fall model
takes **9,840,160 moves**. The largest layer holds 435,355
ground states or 86,456 flight states. The exact E564
7659 control and E569 7660 control remain represented
on their matching dates.

| 7615 root | 7658 support | 7659 support | 7660 support |
| --- | ---: | ---: | ---: |
| Usual X | — | 937.75 | **935.5625** |
| West by 1/16 | 941.3125 | — | 935.625 |
| West by 4/16 | 941.3125 | — | 935.75 |

The usual root has the strongest later turn. The
[pinned support](candidates/earlier-offset-support.fm2)
changes seven inputs on 7616–7622 and one on 7632.
It leaves the roof on 7632 at X957.375, raw +9, horizontal
force 168, facing 3. It first touches the right pipe
on **7660 at X935.5625/Y128, raw −24**, with force 8.
Original-start FCEUX matches all 45 ordered updates.
The route is 10/16 pixel west of E574 at equal support
date and speed. On 7659 it already has X937.0625 and
raw −24, with Y124 one update before support.

Favorable acceleration from the new support projects
X814.0625 on 7710, 18/16 pixel east of the X812.9375
mouth. The ordered return resolves how much of the
positional gain survives to actual Down.

## Return results

Eight native fall tapes reproduce forces 8 through 232
in steps of 32 at the same support. They take 7,723
advances. The return comparison completes **16,567,358
ordered moves**, peaking at 97,387 states in one layer.
All eight phases yield the correct 7712 entry. Force 8
preserves the most westward approach.

| Verified checkpoint | E574 | E579 |
| --- | ---: | ---: |
| First right-pipe X on 7660 | 936.1875 | 935.5625 |
| Grounded left-pipe X on 7710 | 816.125 | **815.5** |
| X on 7711 | 813.625 | **813.0** |
| World 8 latch X on 7712 | 811.125 | **810.5** |
| Playable 8-1 | 7933 | 7933 |

The [retained return](candidates/earlier-offset-return.fm2)
keeps all 10/16 pixel of the support gain. It reaches
raw −40 on 7670 and holds that speed through the latch.
Original-start FCEUX matches all 60 native observations. Continuing
Left+B on 7711 reaches X813.0, one sixteenth east of the
mouth. The single-row Down replay advances to X813.0625
at raw −39 on that frame. The two tile probes still miss
the mouth, and both tapes enter on 7712. E518 remains the
fastest verified route with entry on 7711.

[Roof evidence](evidence.json) · [Return evidence](return-evidence.json) ·
[Early Down evidence](boundary-evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E579-four-two-earlier-west-offset-turn
python3 -B "$experiment/west_turn.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/return_turn.py" | diff -u "$experiment/return-evidence.json" -
python3 -B "$experiment/return_turn.py" --boundary | diff -u "$experiment/boundary-evidence.json" -
```
