# E575 · Compare one more sixteenth on the low roof fall

R000 is the timing reference. E573's actual Y40 route
reaches X935.875/Y128 at raw −24 on 7661. Its single
neutral on 7642 avoids a horizontal speed reset beside
the roof when the left-side probe is still at Y55. That
approach carries raw −5 into the critical row. Check if a
different preparation brings more westward speed to the
same clear side of the roof before the turn ends.

## Bounds

1. Authenticate the measured E573 Y40 roof roots on 7627
   and the coast witness through its 7661 first support.
   Keep camera X770, warp control 6 and the original 7161
   source. Check ordered movement and loaded terrain.
2. Compare each of the actual usual-X and 1/16-pixel-west
   Y40 roots. From 7628 allow every modeled ground mask
   without A up to the first dry east run-off on 7632 or
   7633. Continue with all four independent air directions
   through the first Y128 right-pipe support on 7661 or
   7662, excluding a second roof landing and the separate
   east wall. Reuse E534's favorable speed allowance and
   exact collision order. Allow 3 million moves and 150,000
   distinct states per layer in each of four cohorts. Keep
   any incomplete comparison explicit.
3. The 7661 screen includes the X935.875 support to retain
   the control. The 7662 screen requires X933.3125 or
   better at raw −24, one sixteenth better at the same
   favorable return pace. Compare the best X, first cap,
   speed around the critical roof-side sample and stored
   support force. A new projected lead earns one FCEUX
   replay from power-on through the observed support.
   Only a physical lead over E574's favorable 7710 position
   earns a return comparison. A frame-rule candidate must
   begin playable 8-1 by 7912 and pass the calibrated full
   timing. Preserve both ports, opposing directions and
   commands. Keep bulk work in ignored E575.

## Results

Both 7627 roots have raw +18, force 48 and facing 3.
The usual root is at X953.625 and the west root is at
X953.5625. The comparison finishes all four cohorts in
**11,482 ordered moves**. Only the west root on the 7632
release reaches its target. Eight states tie X935.875 on
7661, with force 16 through 240 in steps of 32. The stored
force varies during the capped fall. The set includes the
original-start E573 control, which enters the Y55 update
at raw −5 and first reaches raw −24 on 7654.

| 7627 root | Release | Support date | Target X | Supports at target |
| --- | ---: | ---: | ---: | ---: |
| Usual X | 7632 | 7661 | 935.875 | 0 |
| Usual X | 7633 | 7662 | 933.3125 | 0 |
| West X | 7632 | 7661 | 935.875 | 8 |
| West X | 7633 | 7662 | 933.3125 | 0 |

The strongest favorable 7710 position stays X816.875,
2.1875 pixels east of E574's corresponding projection.
No new movie qualifies for replay or another return trial.
The result covers the two measured roots and the specified
ordinary run-offs.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E575-four-two-later-low-roof-release
python3 -B "$experiment/low_release.py" | diff -u "$experiment/evidence.json" -
```
