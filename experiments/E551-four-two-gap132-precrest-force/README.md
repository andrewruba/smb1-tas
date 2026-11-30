# E551 · Retune the pre-crest force on the faster gap-132 route

R000 is the full-run reference. E549 reaches X894.75 on 6982
and X1074.75 on 7054 with a 132-pixel camera gap. Its
comparison starts from three E436 coasting phases on the
6944 floor. In E479 and E483, a single or paired B-only
row before the walking crest changes the force residue
that survives the 6924 stop and 6932 inward correction.
Those archives continue to the extra east correction on
6933 for gap 133. An earlier Right+B on 6933 uses their
actual earlier contact with E549's faster gap-132 route.
E531 varies the later restart and walking arc instead.

## Bounds

1. Authenticate the E479 paired pre-crest/coast batch and
   both E483 paired batches. Admit actual 6932 east
   corrections with Y65–69, camera X680, X799–800, raw
   zero and side timer 16. Keep the distinct earlier full
   snapshots. Check the original `X_Physics`, `LRAir`,
   `ImpedePlayerMove` and `ScrollHandler` branches. Copy
   each measured controller 1 history from their common
   6887 prefix through 6932, then keep the E549 6933
   Right+B restart through the 6944 support. Allow up
   to 47 changed tapes and 10,000 native advances.
   Verify resulting 6932 full observations against their
   actual archived parents and the restored E549 floor
   against original-start FCEUX.
2. Deduplicate real dry 6944 supports at X680 camera with
   side timer four. Compare all E549 effective grounded
   controls until the 6947 held release and all effective
   running-class A launch directions on 6948–6951. Preserve
   Right+B in air after launch through 6964. Require at
   least 132 pixels at the last hold and raw speed 40 at
   the 6964 pace gate. Allow three million horizontal
   comparisons and 100,000 states per layer. Retain a
   modeled improvement of one sixteenth or more.
3. Select up to six useful distinct prep recipes. Try
   A1/A3 on the chosen launch and the 6987/6988 edge taps,
   requiring real dry shore, cap speed and gap 132 or
   better through 7054. Allow at most 24 changed tapes
   and 49,000 additional native advances. Verify one
   useful actual position from the original start. A
   lead qualifies for one use of E550's proven moving
   lift and vine route through 7163, checking plant
   allocation and pace. Full timing requires the intended
   source by 7160, World 8 by 7710, playable 8-1 by 7912
   and a faster calibrated displayed axe.

Preserve both controllers, all FM2 commands and opposing
directions. Keep bulk work under ignored `local/experiments/E551/`.

### Verify the inherited source brake

After a verified plant-free vine lead, copy the already
successful E550 paired-route brake and Down on 7158–7168
into the original-start E551 vine movie. Verify the actual
engine 3 latch, saved scroll, destination 47/0, camera
X1216 or earlier through descent, and first live intended
room by 7248. If necessary, the ordinary dry brake model
may compare the same-date single-row substitutions from
E550's other successful replay and its two stored
zero-scroll runner-up schedules. This permits up to
seven distinct substitutions, each changing one
controller 1 row. Allow one such changed replay if the
observed dry state predicts an intended zero-scroll
latch. If no single-row variant qualifies in replay, start
E550's existing exact brake comparison from E551's
first dry source support through 7168. Use at most
1.5 million modeled transitions and one original-start
FCEUX play of its earliest leader. The inherited,
single-row and exact checks allow at most one replay
each. A latch at 7168 verifies the composition with
the same timing as E550.

## Results

The 47 archived histories produce 47 distinct 6944
support phases. Replaying the 6933 departure matches
all 141 earlier samples at 6924, 6925 and 6932. The
435,268 movement comparisons find two projected
one-sixteenth leads. One comes from E479's single
B-only row and two crest coasts, and the other comes
from E483's paired B-only rows and four crest coasts.
All eight combinations of their two jump lengths and
two edge-tap dates retain the lead on the dry shore.
The three native batches use 24,888 advances.

The [retained shore replay](candidates/precrest-lead.fm2)
uses B alone on 6889 and 6891 and clears Right while
keeping B+A on 6915–6918. First-floor X on 6944
remains 808.0625. Horizontal force increases from
96 to 120. The A3 launch starts on 6950. Its extra
force reaches raw 40 one update earlier on 6957,
banking the first sixteenth. The native A1 launch
also carries that lead through the earliest shore.
Original-start FCEUX matches 115 native observations.

The [moving-lift and vine replay](candidates/precrest-vine.fm2)
keeps the extra sixteenth on all 200 original-start
samples from 6964 through 7163. Its moving-lift
support starts on 7002 and the vine appears on
7031. The X1352 Piranha stays absent. The movie
reaches X1339.8125 on 7160, **8.1875 pixels short**
of the pipe mouth before braking.

| Frame | X | Y | Camera | State |
| ---: | ---: | ---: | ---: | --- |
| 6944 | 808.0625 | 112 | 680 | First dry floor |
| 6947 | 812.4375 | 112 | 680 | Last held update |
| 6957 | 832.3125 | 80 | 700 | First extra sixteenth and raw 40 |
| 6982 | 894.8125 | 112 | 762 | Bridge at gap 132 |
| 7002 | 944.8125 | 151 | 812 | Moving-lift support |
| 7023 | 997.3125 | 176 | 865 | Direct-shore replay support |
| 7031 | 1017.3125 | 75 | 885 | Vine starts |
| 7054 | 1074.8125 | 176 | 942 | Direct-shore checkpoint |
| 7157 | 1332.3125 | 128 | 1200 | Source pipe top |
| 7160 | 1339.8125 | 128 | 1207 | Unbraked source pace |

The inherited brake accepts Down on 7168 at
X1349.3125, camera X1217 and saved scroll +1.
The next update changes 47/0 to 66/8. Seven
single-row substitutions from E550's stored brake
paths admit one zero-scroll projection. Replacing
Right with simultaneous Left+Right on **7161**
verifies it from the original start. The [retained
source replay](candidates/precrest-intended-source.fm2)
accepts Down on **7168** at X1348.9375, camera
X1216, raw 15 and zero saved scroll. The destination
stays 47/0 through descent and the intended room
is playable on **7243**. The brake spends the
fractional lead by the latch, and both dates tie
E550. No earlier frame rule is verified.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E551-four-two-gap132-precrest-force
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B "$experiment/crest.py" | diff -u "$experiment/evidence.json" -
```
