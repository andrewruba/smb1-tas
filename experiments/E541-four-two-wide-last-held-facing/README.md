# E541 · Preserve facing across the earlier wide camera release

R000 is the full-run reference. E536's earlier X745 release
clears the overhead brick, reaches the lift on 6987 and dry
shore at X1069.5625 on 7044 with camera gap 131. E540 keeps
that pace while using the vine to suppress the source plant.
E536 branches after the last held update. Its archived
6941 first-contact prefix sets facing east on 6964. The same
X with simultaneous facing on that row could double the
first subsequent running adder. E452 and E453 use the earlier
E130 hold on 6963, and E535 uses the later E470 holds on 6966.

## Bounds

1. Authenticate E444's `native-initial` and `native-all`
   and E449's `native` and `after-hold` receipts. Keep actual
   first-Y176 floor states with camera X745 and timer five
   on 6960 or 6961. Match stock archive horizontal updates
   through their respective 6964 or 6965 release. Read
   `X_Physics`, `OnGroundStateSub` and `ScrollHandler`, verify
   the loaded side, floor, and overhead rows, and keep the
   real held camera throughout the four grounded updates.
2. Compare all distinct nonnegative grounded controls from
   those first-floor states. On the actual last held update
   require at least 131 integer camera pixels. Keep the
   farthest X for each exact motion state within a measured
   gap. From the released floor, compare fresh A5–A7 on
   6970–6972 and independent ordinary air directions through
   6982 under E535's head/side screen. Record any wider hold
   separately from pace. Allow 12 million checks and 120,000
   states per layer. Test at most three actual qualifying
   preps with a faster line or wider camera at pace. Allow
   up to nine native trajectories and 24,000 advances through
   7059. Check first true lift and dry shore support.
3. A raw-40 shore lead at gap 131, or a physically wider gap
   at its pace, earns a real vine test. Use the leading actual
   lift path and fresh A20/A22/A24 from the supported dates
   on 7003–7004. Allow six histories and 8,000 advances through
   7080. Require actual vine growth and absence of the X1352
   plant after its allocation check. Copy E540's proven near
   and tall sequence into up to two new qualifying vine
   prefixes. Test to 7163 in at most 8,000 more advances.
   Pin the most advanced real plant-free line from original
   start, or a verified new shore if the vine does not carry.
   A safe earlier mouth needs actual Down and 47/0 through
   descent before World 8 and displayed-axe verification.

Preserve both controllers, original FM2 commands and simultaneous
directions. Keep bulk output under ignored `local/experiments/E541/`.

## Results

Four archive batches yield five distinct first-floor states.
The dry model matches all 436 measured held updates.
Both first-floor dates cap the final held position at X876.75
with gap 131. The model makes 5,572,799 comparisons. In this
window, the better 6960 cohort reaches X915.1875 on 6982 with
A5–A7 on 6971. Its 6972 jump reaches X914.9375. The 6961
cohort reaches X912.75 with A5–A7 on 6972.

The leading actual prefix comes from E444's `native-all`
`launch-6925`. It holds Left+Right on 6961–6964. At the
same X876.75 on 6964 as E536, Mario faces both ways and has
horizontal force 128. E536 faces east and has force 136.
The doubled running adder on 6965 raises raw speed to 26
where E536 reaches 25. The line uses Left on 6970, fresh
A+Right+B on 6971–6975 and then Right+B through the lift.
The seven native prep trials all reach the lift and retain
at least 6/16 more pace on dry shore than E536. The fastest
short hold lands on the lift at 6987 and reaches dry shore
at X1070.1875 on 7044, 10/16 pixel ahead of E536.

The six vine trials all retain the faster line. The retained
A22 on 7003 triggers the vine on 7024 and regains dry ground
on 7052. The source Piranha stays absent in both of the
tested near/far continuations. Near A17 on 7057 with tall
A30 on 7088 retains the full lead. Tall A29 hits the pipe side.
The four native batches total 30,119 advances.
The [retained replay](candidates/wide-held-carry.fm2) matches
all 204 full observations from original-start FCEUX.

| Frame | X | Y | Camera | Observation |
| ---: | ---: | ---: | ---: | --- |
| 6978 | 905.1875 | 141 | 774 | Clears overhead brick |
| 6987 | 927.6875 | 137 | 796 | First true lift support |
| 7024 | 1020.1875 | 77 | 889 | Vine starts |
| 7052 | 1090.1875 | 176 | 959 | Dry shore at raw 40 |
| 7146 | 1325.1875 | 120 | 1194 | Falls toward source pipe at raw 40 |
| 7152 | 1340.1875 | 128 | 1209 | Dry pipe top with destination 47/0 |
| 7155 | 1347.6875 | 128 | 1216 | Last camera-safe foot |
| 7156 | 1350.1875 | 128 | 1219 | Camera exceeds safe source boundary |
| 7157 | 1352.6875 | 128 | 1221 | Destination changes to 66/8 |

At 7146 the recorded vertical fields `$009F`, `$00B5`,
`$00CE`, `$0416`, `$0433`, `$0434`, `$0706` and
`$070A` are 3, 1, 120, 216, 96, 160, 1 and 144.
The straight approach needs another 5/16 pixel to reach the
shallow mouth at its last safe frame. The original-start
replay verifies the 10/16-pixel carry through the lift,
vine and pipe approach. Frame-rule timing remains open.

[Replay evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E541-four-two-wide-last-held-facing
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B "$experiment/held.py" | diff -u "$experiment/evidence.json" -
```
