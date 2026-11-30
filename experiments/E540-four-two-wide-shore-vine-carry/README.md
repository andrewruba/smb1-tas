# E540 · Carry the earlier wide lift transfer through the vine

Use R000 for full-run timing. E536's independently pinned
earlier gap-131 transfer lands on the lift on 6987 and
reaches dry shore at X1069.5625/Y176 on 7044, raw 40.
It gains 61/16 pixel over E472's later wide shore.
E446 suppresses the source Piranha with a lift jump
from a faster X line. Its vine starts on 7027. Try the
same physical path on the new lift. A different camera
and vine phase may preserve the running lead without
an occupied plant or may change source slot conditions.

## Bounds

- Authenticate E536's actual 6971 A5 early-wide lift
  and original-start trace and the E446 vine control.
  Compare lift support and A release. Use stock
  `CheckForJumping`, `HeadChk`, `VineBlock` and the
  collision and allocation order already measured
  in E446 and E506. The coin brick must be cleared
  before the vine. Source destination needs 47/0,
  including the post-latch scroll.
- Begin at 7002 in the pinned E536 tape. Try fresh A
  on 7003–7012 with a continuous 16, 20, 22, 24, 26,
  28 or 32 updates while Mario is still supported.
  Use Right+B otherwise to 7080. Keep the running
  line, vine activation, first shore after the jump
  and plant allocation separately. Allow 70 native
  schedules and 14,000 advances. Check a restored
  control through the overlap.
- For the best plant-free cap approach, or the
  original E536 shore if none, compare up to 60
  near-pipe launches on 7057–7066 with A17, A21,
  A24, A27, A29 or A31. From at most two observed
  raw-40 near-pipe or ledge phases, allow up to
  100 fresh far-pipe launches on 7086–7106 with
  A14, A18, A22, A26 or A30, from actual footing.
  Select dates with distinct footing and a clear
  A edge, with at most ten dates per phase. Use
  at most 32,000 further native advances combined.
  Pin the strongest new plant-free route or cap
  carry from the original start through 7160.
  Score the actual camera-safe foot and pace. For
  a physical intended mouth, verify effective Down,
  destination through descent, World 8 by 7710,
  playable 8-1 by 7912 and calibrated displayed axe.
- Preserve both controller ports, all FM2 commands
  and simultaneous direction bits. Keep bulk traces
  under ignored `local/experiments/E540/`.

### Check the new plant-free descent

The selected vine carry reaches 7146 at X1324.5625/Y120
with gap 131, destination 47/0 and raw 40. Authenticate
its actual descent against E351's ordered source tiles
and the 14 pinned transitions through 7160. Reuse E450's
favorable dry horizontal and repeated foot allowance
from this measured root. Apply the camera X1216 ceiling
and compare the 7160 mouth. Allow up to nine million
ordered updates. Any qualifying grant needs a separately
measured controller path and original-start check.

## Results

There are nine fresh lift dates. The 63 tested jumps
give 22 vine bumps and 22 plant-free capped shore
recoveries. The selected A22 on 7003 bumps the vine on
**7024** at X1019.5625/Y77, three updates earlier than
E446. It regains Y176 ground on **7052** at X1089.5625,
three updates earlier than E446. It retains the original
raw-40 X line and gap 131.

The [retained replay](candidates/wide-vine-source.fm2)
then uses A17 on 7057 and A30 on 7088. The two pipe
batches compare 60 near and 25 far trajectories.
The three native batches take **36,790 advances**.
The retained case is the only one still on the full
pace line on 7152. FCEUX from the original start
matches all 159 shared samples. The X1352 source
Piranha stays absent through the measured horizon.

| Checkpoint | X | Y | Camera | Destination |
| ---: | ---: | ---: | ---: | --- |
| 7146 | 1324.5625 | 120 | 1193 | 47/0 |
| 7152 | 1339.5625 | 128 | 1208 | 47/0 |
| 7155 | 1347.0625 | 128 | 1216 | 47/0 |
| 7160 | 1359.5625 | 128 | 1228 | 66/8 |

The unchanged cap approach crosses the safe camera
boundary after 7155. The ordered check matches 14
pinned updates and completes **3,222,806** favorable
dry movement comparisons. It grants first westward
resets on 7150–7152. Its farthest safe shallow foot
is X1347.9375 at camera X1216 on 7156, one sixteenth
before the mouth. No such mouth qualifies by 7160.
The new route retains a plant-free, earlier vine
phase through the source approach.

[Replay evidence](evidence.json) ·
[Ordered source evidence](source-evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E540-four-two-wide-shore-vine-carry
python3 -B "$experiment/shore.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/source.py" | diff -u "$experiment/source-evidence.json" -
```
