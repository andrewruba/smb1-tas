# E552 · Convert the gap-133 bridge to a source entry

R000 is the scoring reference. E479 gains 1/16 pixel
on the gap-133 bridge and reaches the dry shore directly
at X1073.3125 on 7054. Its inherited A tap on 6988 skips
the moving lift. E436 reaches that same lift by stepping
off the bridge with Right+B. Try that ordinary release on
the different gap-133 bridge, stand on the lift, then
bump the vine before the source plant allocates.

A cap line from E479 reaches X1348.3125 on 7164. Gap 133
leaves camera-safe pipe contacts in X1348 and X1349. This is
wider than E550's gap-132 descent, but the gap-133 cap line
is slower. Test whether the extra column supports a 7167
entry with a different landing phase. The project frame-rule
deadline remains 7160. Read the stock platform, jump, camera,
foot, and pipe branches and distinguish a local working
source from an earlier scoring split.

## Bounds

1. Authenticate E479's original-start faster bridge and
   recorded shore. Remove the one-update A on 6988 and
   measure actual lift support with Right+B in one
   control tape through 7020 and at most 7,100 updates. From the
   first ten actual supported lift rows, try fresh A on 7003–7014
   with A20/A22/A24/A26/A28/A30/A32/A36. Limit to 80
   tapes and 16,000 native advances through 7086. Keep up
   to two distinct plant-free vine phases with raw-40
   horizontal pace and gap 133 on the dry shore.
2. From those phases check fresh near A27–32 on 7067–7069,
   ending the near screen on 7111. Select up to three
   distinct measured raw-40 near roots with a true tall
   takeoff from X1195–1214/Y112. Use their first two
   supported A dates on 7106–7110 and A18–24. Limit the
   near stage to 36 tapes and 12,000 native advances, and
   the tall stage to 42 tapes and 16,000 native advances
   through 7174. Require normal pipe-top support with
   destination 47/0, plant absent and the gap retained.
3. Compare up to two full-pace distinct source landings.
   On each, change only one input to neutral, B-only or
   Left+B on the first shallow landing update or either
   of its two predecessor updates. Compare at most 18
   tapes and 15,000 native advances, using the archived
   parent trace for each. Use the measured ground starts
   and E289's exact horizontal recurrence, preserving
   the actual old facing, cache, force and timer. Allow
   three million movement checks through 7170. A safe
   Down must store zero scroll, or verify an actual
   camera-safe positive-scroll descent in FCEUX. Use
   one original-start replay of the earliest qualifying
   entry. If its preceding observed update holds a newly
   reached aligned pipe foot with positive camera step,
   move Down one row earlier as the second original-start
   replay. Keep one best useful approach where entry fails.
   Measure the intended 47/0 room through 7248. Only
   47/0 through descent, World 8 by 7710, playable 8-1
   by 7912 and the calibrated axe establish a timing gain.

Preserve both ports, FM2 commands and opposing directions.
Keep bulk files in ignored `local/experiments/E552/`.

## Results

Removing A on 6988 retains raw 40 and gap 133. The bridge
release lands on the moving lift at **X945.8125/Y152 on 7003**.
Of 80 supported jump schedules, 37 bump the vine at cap pace
and keep the X1352 Piranha absent. The selected A24 on 7007
starts the vine on 7032 and lands on the dry shore on 7060.

The 36 near and 42 tall trials yield 33 full-pace source
footings. The selected near A31 on 7067 and tall A20 on 7108
land at **X1333.3125/Y128 on 7158**. The ordinary running line
reaches X1348.3125 at camera X1215 on 7164. It still advances
too much camera on that update for a correct descent.

The 18 single-row approaches and their controls produce
nine distinct grounded starts. E289's recurrence checks
3,993 movements through 7167 with no zero-scroll entry.
Seven starts first qualify on 7168, after 106,695 more checks.
The retained recipe uses neutral on 7156 to change the
landing force and the measured ground brake after 7158.
The bounded native stages total 177 changed tapes and
63,823 updates, including restored controls.

| Down update | X on latch | Camera | Saved scroll | Observed outcome |
| ---: | ---: | ---: | ---: | --- |
| 7167 | 1348.0 | 1215 | +1 | Camera passes X1216 on 7169. The destination becomes 66/8 on 7170. |
| 7168 | 1348.9375 | 1215 | 0 | The descent keeps 47/0. The intended room is playable on 7243. |

Both rows are original-start FCEUX replays. The
[retained movie](candidates/gap133-intended-source.fm2) keeps
the camera one pixel farther west than E550 at the same
7168 latch. It matches the correct destination across all
49 descent observations. The extra camera pixel allows
one +1 scroll update in the earlier attempt, and the same
saved movement applies again while Mario descends. The
result verifies a distinct working gap-133 source entry
without an earlier 4-2 or 8-1 timing result.

```sh
set -o pipefail
experiment=experiments/E552-four-two-gap133-vine-source
python3 -B "$experiment/source.py" --entry | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/source.py" --csv | diff -u "$experiment/results.csv" -
```

[Evidence](evidence.json) · [Tall-jump results](results.csv)
