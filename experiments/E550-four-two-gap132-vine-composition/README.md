# E550 · Remove the source plant on the true gap-132 route

R000 is the timing reference. E468 carries a real
132-pixel camera gap to X1339.4375 on 7160. Its source
Piranha kills the run on 7163, one update before the
dry cap line reaches the mouth. E436 has the same
horizontal line while riding the lift on 7002–7011.
On the inherited jump the head approaches the vine
one or two vertical pixels too low before passing
its east edge. An earlier lift launch could create
the vine and retain the missing source-plant slot
while keeping the full horizontal line.

## Bounds

1. Authenticate the E436, E466 and E468 original-start
   controls. Check `CheckForJumping`, `HeadChk`,
   `VineBlock` and the original source-plant
   allocation. Start on the E436 lift on 7006.
   Compare fresh A on 7007–7012 with A12, A16, A20,
   A22, A24, A28, A32 or A37. Use Right+B outside
   the jump and observe through 7086. Allow 48
   native movies and 12,000 advances.
2. Verify actual vine growth, clear passage of the
   coin brick, sufficient dry shore and the X1352
   plant slot. For up to two cap pace, plant-free
   phases, apply the known E468 A30/A20 near/tall
   sequence, and up to two supported neighboring
   takeoffs per phase. Allow six controller tapes
   through 7174 and 9,000 native advances. Require
   at least gap 132 and score a real earlier safe
   foot relative to the E468 plant-bearing movie.
3. For a usable foot, compare the exact ordinary
   ground brake at camera X1216 or earlier. Allow
   1.5 million movement checks from the first Y128
   source footing and at most two actual Down
   movies. Pin one successful intended 47/0
   descent or distinct useful plant-free position
   from original start in FCEUX. Only source by
   7160, World 8 by 7710, playable 8-1 by 7912
   and calibrated displayed axe count for timing.
   Preserve both controller ports, commands and
   opposing directions. Keep bulk traces under
   ignored `local/experiments/E550/`.

### Carry the new early launch into the vine

E549's pinned 6950 takeoff banks another 5/16 pixel on
the same running line. Copy only its 6945–6964 controller
1 rows into the selected E550 lift and vine approach,
keeping the moving-lift route and its takeoff, near and
tall jumps. Replay one such original-start composition
through 7174 and check the actual support, actor inventory
and maintained 132-pixel gap. If it ties or improves the
source pace, use its measured first Y128 support for the
planned brake comparison. This adds one pinned approach
and uses the same two-movie Down budget.

## Results

The 48 lift trials produce 18 successful vine contacts.
All 18 keep cap pace to dry ground and suppress the
X1352 source Piranha at allocation. The selected
A28 on 7007 starts the vine on **7031** and reaches
dry ground on **7059**. A30 on 7067 and A20 on 7108
continue to the source. All six pipe schedules stand
on the source top on 7158. The lift and pipe batches
take **19,356 native advances**. The [first replay](candidates/gap132-vine-source.fm2)
matches all 169 native observations from original start
and keeps the plant absent through 7174.

The E549 inputs compose with the moving lift. FCEUX
matches all 43 shared samples before the second-strip
edge. The 5/16-pixel lead holds on every measured update
from 7006 through 7163, with raw 40 and gap 132.
The vine still starts on 7031 and the source Piranha
stays absent. The composed line lands on the source
top at X1332.25 on **7157**, one update earlier.
It reaches X1339.75 on 7160, **8.25 pixels** short
before braking.

The exact brake comparisons take **93,789** movement
checks. Both approaches first accept a zero-scroll
Down on **7168** at X1348.9375, camera X1216 and raw 15.
Both original-start FCEUX movies keep 47/0 through the
entire descent and reach playable control in the
intended warp room on **7243**. The [retained entry](candidates/gap132-vine-intended-source.fm2)
includes E549's earlier takeoff. The later brake
spends its 5/16 lead by the latch. The accepted source
entry is seven updates after E311's 7161 route. It
establishes a working plant-free gap-132 continuation
without an earlier 8-1 timing claim.

[Vine evidence](evidence.json) · [Source replay evidence](entry-evidence.json)

```sh
set -o pipefail
experiment=experiments/E550-four-two-gap132-vine-composition
python3 -B "$experiment/vine.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/latch.py" | diff -u "$experiment/entry-evidence.json" -
```
