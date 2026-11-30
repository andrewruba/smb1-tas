# E509 · Compose measured 4-2 hold phases with the plant-free running launch

R000 is the 17,868-frame reference. E481's intended-destination
approach holds 131 camera pixels and reaches the source top on
7148 at raw 40. That is the first possible date at that cap
line. Both of its checked descents reach X1347.9375 at camera
X1216. A useful fractional reserve must be carried from upstream
or supply a different real camera hold before the source foot.

E480 gains 36/16 pixels on its run to the bridge by moving the
first grounded A from 6944 to 6941 and setting left facing before
that launch. It searches one original-start phase of the final
stacked-brick hold. E461 retains other measured states at the
same X812.75 on 6938, as well as nearby ground states with other
force and facing. `X_Physics` chooses the friction before the
grounded facing update. The earlier A preserves the prepared
facing in the air. A second measurable increase could survive
at raw 40 before the near and tall pipes.

## Bounds

1. Authenticate E461's complete 618-input native batch and E480
   and E481 original-start traces. Keep each distinct ordinary
   Y112 grounded motion phase of the final 6938 hold at gap 131,
   with raw speed at least 20 and collision bits clear. Verify
   the original E480 movement and camera through 6955. Compose
   all stock effective grounded horizontal classes up to fresh
   running A on 6940–6943. Compare all effective launch masks,
   then use continuous Right+B airborne motion through 6955.
   Keep X, force, directions, speed and camera. Track the best
   X and raw speed at each date and vertical class separately.
   Use no subsequent terrain correction in this dry comparison.
   Allow one million model checks and 120,000 states per layer.
   If continuous Right+B ties the cap line, repeat the comparison
   with all ordinary airborne directions each update. Use the
   same limits. A better airborne position must recover a real
   controller sequence before using the native continuation.
   If the measured phases still tie, independently compare all
   four grounded held updates from the exact 6934 floor. Check
   the loaded foot and side rows across the full cap allowance.
   Compare only new reachable 6938 phases with the same early
   launches and all ordinary airborne directions.
2. A one-sixteenth lead at raw 40 and gap at least 131 on 6955
   earns up to eight distinct launch recipes. Compare A holds
   of one, two and four updates in the original game through
   the bridge, lift, vine and dry shore. Apply E481's proven
   plant-free near/tall suffix to promising states. Allow up to
   24 changed movies and 24,000 native moves through 7163.
   Verify the original-start prefix, both controller ports,
   simultaneous directions and reset/command bytes. Replay one
   useful new lead from power-on in pinned FCEUX.
3. An actual source foot at camera X1216 or earlier earns an
   effective Down test through correct 47/0 on 7160, World 8
   on 7710, playable 8-1 on 7912 and the calibrated displayed
   axe. Keep bulk evidence under ignored `local/experiments/E509/`.

## Results

The 618 archived input histories supply **71 distinct last-held
floor phases**. Their later archived observations include 96,
140 and 175 distinct ordinary floor states on 6939–6941.
The original-start E480 control matches all 17 modeled motion
and camera updates through 6955. At the source, E481's running
line is X1330.0625 on 7147 and X1332.5625 on 7148. The right
foot's +12 probe can first sample the source top on 7148.

The measured-phase comparison completes 143,052 checks with
continuous Right+B after takeoff and **527,434 checks** with
independent airborne directions. Both give the same maxima.
The widest grounded layer retains 14,927 states. All surviving
strongest launch classes reach raw 40 with a gap of 131.

| Fresh A update | Best X on 6955 | Sixteenths lost relative to E480 |
| ---: | ---: | ---: |
| 6940 | 847.8125 | 36 |
| 6941 | 850.0625 | 0 |
| 6942 | 849.75 | 5 |
| 6943 | 849.4375 | 10 |

All four held rows from the pinned 6934 floor take 2,130
checks. The loaded foot tiles support the full allowed running
range and both side rows are clear. This yields 217 eligible
motion phases. Of these, 146 are absent from the E461 native
phase set. Their independent ground and air comparison takes
365,449 checks and reaches at most **X848.6875** at raw 40,
22/16 pixel behind the current line.

Across the three completed comparisons, **1,038,065 movement
checks** produce no banked gain through 6955. No new movie
qualifies for the bridge, shore or source continuation. The
comparison covers forward dry preparation and one fresh running
jump on 6940–6943 from the tested hold. A later terrain reset
would require a physically distinct approach.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E509-four-two-stacked-plant-free-restart
python3 -B "$experiment/compose.py" --native | diff -u "$experiment/evidence.json" -
```
