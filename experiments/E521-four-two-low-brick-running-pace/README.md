# E521 · Prepare more running speed for the low-brick clearance

R000 is the full-run timing reference. E519 gains 2.5 pixels
in the air before the lift, then loses the run underneath the
low brick. E520 compares actual late launches with a single
preparation row. Test exact multi-update ground preparation
for the critical 6965–6968 running takeoffs, for which the
first rising head probe at X+8 must be east of X911.

## Bounds

1. Authenticate the original-start E512 and E516 poses on 6953.
   Both are grounded at camera X739 with one held update left.
   Match the exact movement recurrence to the restored floor
   traces. Verify the dry floor and the X896/Y144 brick columns.
2. Preserve the actual 6953 position and motion. Compare all
   effective dry grounded direction/B controls before A on
   6965–6968, then all effective airborne directions through
   the eighth running update. Require a running launch cache
   of at least 25 and nonnegative motion throughout. Within
   an identical horizontal state keep the farthest east X and
   a recoverable button history. The observed positive floor
   movement advances the camera equally after this hold.
   Use at most four million movement checks and 120,000
   simultaneous states. Report any cutoff. Measure whether
   the maximum on each head update clears X904 and improves
   on its original E512 cap comparison.
3. Replay the best eligible recipe per date from the stronger
   prefix, trying A15, A17, A19 and A21. Limit native playback
   to 16 tapes and 9,000 advances through 7059. Record actual
   head contact, raw-40 shore X and gap. Pin a real leader
   from power-on if it survives. A usable positive shore
   lead may earn the intended source by 7160, World 8 pipe
   by 7710, playable 8-1 by 7912 and calibrated axe. Keep all
   commands, both controller ports and opposite-direction rows.

Bulk output stays under ignored `local/experiments/E521/`.

### Finish the second starting phase

The four-million check limit completes all four E512 dates and
the first E516 date. Repeat the same calculation at eight
million checks to finish the three remaining E516 dates, with
the same motion rules and 120,000-state limit. Keep the first
cutoff explicit. Only a completed date that clears the loaded
brick and gains a fraction earns a native tape.

## Results

Both restored ground traces match all 36 checked horizontal
and camera updates. The resumed exact comparison completes all
eight cases in **5,469,252** movement checks. The largest
eighth-update layer has 14,082 distinct horizontal states.

| Fresh A | First rising head check | E512 best X | E516 best X | E512 reference X |
| ---: | ---: | ---: | ---: | ---: |
| 6965 | 6972 | 901.625 | 901.5 | 901.5625 |
| 6966 | 6973 | 904.0625 | 903.875 | 904.0625 |
| 6967 | 6974 | 906.5625 | 906.375 | 906.5625 |
| 6968 | 6975 | 909.0625 | 908.875 | 909.0625 |

The earlier E512 arc gains **1/16 pixel** on 6972, but needs
another **38/16 pixels** to clear the loaded brick. This ties
E520's measured A5 bump position. The three later E512 arcs
clear the head threshold at the existing running position.
The E516 roots are farther west on every completed date.
None of the modeled leaders combines brick clearance and a
positive position gain, so the native follow-up gate stays
closed. This comparison covers ordinary nonnegative movement
and running jump profiles that test the brick on update eight.
The E520 original-start witness supplies the verified
equal-pace 6966 clearance and lift support.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E521-four-two-low-brick-running-pace
python3 -B "$experiment/pace.py" | diff -u "$experiment/evidence.json" -
```
