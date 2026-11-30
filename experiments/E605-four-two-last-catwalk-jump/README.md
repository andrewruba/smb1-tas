# E605 · Jump from the last sixteenths of the 4-2 catwalk

Use R000 for timing. E598 launches from Y32 on 7466.
Its normal eastward step would leave the catwalk on
that date at X557.0625. E600 finds small offsets that
keep the last foot on the catwalk on 7466 and walk off
on 7467. A fresh A on 7467 can instead use that last
real support to change the next stair landing.

The stock fresh-jump branch resets its vertical
accumulators. The small horizontal deficit remains
and can change the probes on the staircase and roof.
E579's best right-pipe path samples X958.0/Y52 on
7641, exactly at its last side clearance. A successful
late catwalk jump needs both a useful Y phase and an
input schedule that keeps the westward offset without
touching this side.

## Bounds

1. Authenticate E598's retained FCEUX catwalk, E600's
   matched source and E579's original-start ordered
   corner. Check the actual last catwalk and early
   stair tiles and the 7161 source and 7236 room
   milestones. On 7465 and 7466 compare Right+B,
   B alone and Left+B independently. Require an
   intact Y32 ground state on 7466, released A and
   a 2–8 sixteenth X deficit. On 7467 test a fresh
   Right+B+A held 1–32 updates. Continue Right+B
   through the first post-launch footing or 7526.
   Keep a Y96 support through 7524 at raw 40 and
   no more than eight sixteenths behind the cap line.
   Allow 9 preparation pairs and 22,000 ordered moves.
2. From up to four distinct eligible Y96 footings,
   compare one renewed main-roof jump after 1–3
   grounded updates with A held 10–32. Keep a real
   cap-speed Y32 roof footing and its two fractions.
   Test a horizontal phase match to E579 on 7615
   from up to two on-pace approaches. Compare Right+B
   with B alone on up to 32 verified airborne or
   grounded cap rows, keeping the actual A schedule,
   X and vertical fields. Allow 150,000 checks across
   the matched route and the roof-jump comparison.
   Compare the fixed E579 turn and independently
   vary one direction on 7637–7642. Check all dated
   first Y128 supports through 7661 and favorable
   X on 7710. Preserve the earlier catwalk and
   staircase inputs.
3. Replay the strongest actual route and up to
   three comparisons in a native batch within
   11,000 advances. Pin one distinct earlier or
   farther-west footing from original start, or one
   real last-edge launch if the return closes. Check
   actual X770 warp activation when applicable.
   A timing candidate must enter World 8 by 7710 and
   verify playable 8-1 on 7912 and the calibrated
   displayed axe. Preserve both ports, commands and
   simultaneous directions. Keep bulk work under
   ignored E605.

### Check adjacent force phases at the new shifted X

The matched fast fall hits the roof side on 7641 unless
it coasts one update earlier. The coast preserves the
side clearance but costs westward speed. Keep its
recorded 3/16-pixel shift and fast fall profile. Reuse
the exact 7615 coasting preparations to check stored
forces 0, 4, 8, 16, 20 and 24, where reachable at the
same horizontal motion. Keep the E579 ground turn fixed
and compare the same one-row corner changes. Allow
7,500 ordered moves in this follow-up. A result beating
E579's projection earns one new original-start pin.

## Results

Four of the nine preparation pairs keep Y32 support on
7466 at X556.875/raw +38. A fresh A on 7467 restores
raw +40 and clears the old vertical carry. Across 128
first-jump schedules, the 7,176 movement checks find
12 distinct eligible Y96 footings. The earliest is
**7521 at X694.375**, two updates before the inherited
E598 Y96 support and 3/16 pixel west of the cap line.

The main-roof and phase comparisons use 33,668 checks.
They include 211 cap-speed roof approaches. Both fast
and slow dry patterns reach Y32 on **7546 at X756.875**.
The selected movie uses B alone on 7465, Left+B on
7466, A13 on 7467 and A16 on 7522. Omitting Right on
7468–7473 matches E579's 7615 horizontal movement,
including stored force 12, at X929.375. Warp control 6
activates on 7596 and **camera X769 stays locked**
through right-pipe support. The inherited path locks at
X770.

| Fast fall | Last roof-side sample on 7641 | First right-pipe support on 7660 | Favorable X on 7710 |
| --- | --- | --- | ---: |
| E579 | X958.0/Y52, raw −5 | X935.5625/raw −24 | 814.0625 |
| E605 with the fixed turn | X958.8125/Y52, raw 0 after contact | X941.9375/raw −24 | 820.4375 |
| E605 with a coast on 7640 | X958.0/Y52, raw −4 | X936.75/raw −24 | 815.25 |

The single coast recovers **83/16 pixel** from the
shifted fixed turn. The slow pattern's best one-row
change lands at X935.5625 on 7661, one update later
than E579. The six neighboring fast force phases take
6,900 checks. Force 0 models support at X936.625 on
7660, 17/16 pixel east of E579. It does not qualify for
the additional original-start comparison.

The [retained movie](candidates/last-catwalk-jump.fm2)
matches all 198 native RAM samples through 7661 in
original-start FCEUX. The final native comparison uses
8,055 advances. A preliminary comparison and FCEUX
replay ended at the Y96 footing on 7521 before the
phase matching was completed. The distinct staircase
and locked-camera setup saves no frame rule.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
set -o pipefail
experiment=experiments/E605-four-two-last-catwalk-jump
python3 -B "$experiment/last_catwalk.py" --play | diff -u "$experiment/evidence.json" -
```
