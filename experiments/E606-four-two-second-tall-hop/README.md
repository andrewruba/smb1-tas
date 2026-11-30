# E606 · Clear the tall plant from the renewed early pipe foot

R000 is the displayed-axe timing reference. E601's first
camera hold reaches the tall-pipe body at Y80 on 7092.
Its original-start short jump dies at the tall Piranha.
The same batch contains real returns to the Y64 pipe
foot on 7109–7111. Those continuations kept Right+B
after the return. This compares a second fresh jump
from that support. The 7110 return at X1243.3125 can
rise once before its first horizontal overlap, then
try to pass over the plant on the next collision check.
An earlier return may need a small approach trim to
separate those two checks.

The verified plant collision uses the player's
incoming box before terrain correction. Its first
horizontal overlap can occur at X1246, and it checks
on alternate updates. The plant's Y and the player's
size, actual stored bounding boxes and frame counter
will be measured. A plant clearance only counts as
useful source progress if the held camera, movement
pace and intended pipe destination survive together.

## Bounds

1. Authenticate the original-start E601 Y80 replay
   and E601's archived native post-contact trials.
   Use their actual Y64 returns on 7109–7111 from
   `body7093-p_L_-a1`, `body7094-p_L_-a1`,
   `body7094-p___-a1`, and `body7094-p_L_-a2`.
   Compare one to three early steering updates with
   Left+B or B alone on the 7109 route, ending on
   7108 or 7109, through 7111. Allow 12 modified
   movies and 8,000 advances. Broaden no other part
   of the original approach.
2. Keep the actual 7109 untrimmed foot, the two
   distinct X positions on 7110 and the 7111 foot.
   Add at most one useful trimmed foot, prioritizing
   early support and actual forward separation at a
   position west of the first horizontal overlap.
   From each root, compare the inherited running
   control to a genuine fresh A on the next update.
   Hold A 4, 8 or 12 updates with initial Right+B,
   Left+B, Left+Right+B or B alone, returning to
   Right+B on the next update. Cap this comparison
   at 65 movies and 14,500 stock advances through
   7160. Measure first plant passage at X1267,
   first cap, last-brick and source-foot geometry,
   camera gap and the intended mouth at 7160. Compare
   the measured X with the generous continuous-cap
   bound at the E599 early-body and 7160 deadlines.
3. If a route clears the tall plant at cap and gains
   usable camera separation, consider its first actual
   dry support by X1312. From the fastest such distinct
   foot, compare a fresh jump on the first available
   update, or one update later, with A1, A3 or A8,
   initial Right+B or B-only and inherited Right+B
   after the first update. Allow 12 movies and 9,000
   advances through 7160. A physically safe mouth
   earns one real zero-scroll Down check. Pin up to
   two useful physical leads from original start.
   Qualifying timing needs 47/0 on descent, World 8
   by 7710, playable 8-1 by 7912 and the calibrated
   displayed axe check.

Keep both ports, FM2 commands and simultaneous
direction bits. Store bulk output in ignored
`local/experiments/E606/`.

### Check the 7109 returns against the first collision sample

The first replay with clearance uses the later west
foot on 7110. Its 7111 sample is clear horizontally
and its 7113 sample is clear vertically. The 7109
returns start rising one update earlier. A slower trim
could keep the second rising pose west of X1246 on
7111, while retaining the 117-pixel camera gap.
From all 12 existing trimmed 7109 supports, begin A8
on 7110 with Right+B, Left+B for one update, or
Left+B for the first two updates. Keep Right+B for
the rest. Allow 36 movies and 11,200 stock advances
through 7160. Rank only actual plant passage with cap
and destination 47/0. Pin up to one route if its
surviving separation or pace improves the first
second-hop replay.

## Results

All 12 prelanding trims keep genuine Y64 support on
7109. Among the 65 initial continuations, 12 pass the
plant and one regains the running cap. From the
7110 foot at X1243.3125, the [first retained movie](candidates/second-tall-plant-clearance.fm2)
uses Left+B+A on 7111 and Right+B with the remaining
seven A updates. It passes X1267 on 7127 at separation
115. At the 7111 collision check, Mario's right edge
is 128 and the plant's left edge is 130. On the next
check, the player's lower edge is 84 and the plant's
upper edge is 87. The six follow-up jumps from the
7133 support produce no better approach.

The overlap-directed comparison gives 14 clearances
in 36 movies. Eleven regain cap at separation 117.
The [earlier clearance](candidates/earlier-tall-plant-clearance.fm2)
uses Left+B on 7107–7108 and a fresh Right+B+A8 starting
on 7110. It keeps the player's right edge one pixel
west of the plant on 7111 and goes above it on 7113.

| Checkpoint | Frame | X/Y | Raw | Camera |
| --- | ---: | ---: | ---: | ---: |
| Renewed tall foot | 7109 | 1243.75 / 64 | 14 | 1126 |
| First collision sample | 7111 | 1245.8125 / 56 | 17 | 1128 |
| Past the tall plant | 7126 | 1267.6875 / 45 | 24 | 1150 |
| Running cap | 7148 | 1309.875 / 104 | 40 | 1192 |
| Source side stop | 7157 | 1331.375 / 142 | 0 | 1215 |
| Source deadline | 7160 | 1330.375 / 155 | 0 | 1215 |

Original-start FCEUX matches all 108 native RAM
samples for each retained movie. The faster clearance
keeps the destination pair at 47/0 through 7160.
Even an immediate running cap from its 7109 foot
could reach only X1328.75 by 7143, short of the X1332
lower-body approach in E601. At the actual deadline,
it is still at the side of the source, with no
dry mouth support. No tested tape reaches a 7160
entry or saves the frame rule.

[Compact evidence](evidence.json) · [Continuation rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E606-four-two-second-tall-hop
python3 -B "$experiment/second_hop.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/second_hop.py" --csv | diff -u "$experiment/results.csv" -
```
