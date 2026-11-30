# E576 · Reach the tall pipe directly from the early shore

R000 is the timing reference. E572 reaches the dry shore
on 7052 at X1086, two updates before E311. Its inherited
first near-pipe jump starts on 7062 and stands on the
near pipe on 7075. The second jump reaches the Y112
ledge on 7100 and the third lands at Y64 on 7114.
E563 starts at the 7100 ledge. E512 starts at a
different position and camera gap on 7052.

The loaded near pipe starts at X1152 and the tall
pipe starts at X1248. Small Mario's right foot is X+12.
At E572's running pace a true near footing can start
on 7074 and a true tall footing on 7112. Try landing
on the near pipe from a fresh earlier shore jump,
rolling along it at cap, then jumping directly to the
tall pipe above the intervening ledge.

## Bounds

1. Authenticate E572's original-start shore and source
   plus its earlier wrong-room comparison. Verify all
   three loaded pipe columns and stock foot, head and
   side order. Start after 7052. Compare fresh A on
   7053–7062 using A5/A6/A7/A8/A9/A10/A12/A14/A16/A18/A20.
   Use Right+B after the launch sequence through 7090
   without the inherited second near jump. Allow 110
   changed tapes and 12,000 native advances. Require
   a true Y128 near-pipe support at raw 40 and gap 132.
2. From up to two actual near support histories,
   try the earliest five and latest two supported fresh
   A dates on 7075–7088. Hold for 17–30 updates,
   with Right+B otherwise. Compare up to 196 tapes
   and 21,000 advances through 7116. Keep real cap
   Y64 supports by 7114. Track actual intermediate
   solid contact and plant clearance.
3. From up to three useful measured tall roots, prefer
   earlier support, followed by a different cap phase.
   Use their first two distinct fresh A updates through
   7116 with A5–10 or A14. Compare unchanged Right+B
   and the two measured E559 landing inputs on 7150/51.
   Use up to 84 tapes and 17,000 advances through 7156.
   Measure the earliest genuine source support and the
   cap X. At ordinary cap E572 reaches only X1331.0
   on 7150, while the source's X1344 column needs
   X1332 with the right foot.
4. Check the E557 exact brake on distinct real 132-gap
   source floors through 7160 and 7161, with one
   million checks. An earlier real tall footing that
   reaches the 7161 control, or a stronger source
   preparation, earns one original-start FCEUX pin.
   If neither continuation qualifies, verify one
   actual earlier cap tall footing as a setup only.
   Verify correct 47/0 through descent and intended
   room by 7240. Only World 8 by 7710, playable 8-1
   by 7912 and the calibrated axe count for timing.

Preserve FM2 commands, both controllers and opposite
directions. Keep bulk work under ignored E576.

### Carry the earliest footing with the matched rehop

If the first two fresh launches from the 7112 footing
miss the best source, compare the measured
neighboring 7113 route's winning 7115 A hold and
landing inputs. Require true cap support with A
released at 7114 on the earlier tape. Carry exactly
one such measured comparison through 7156 within
7,400 native advances. Use the original exact-brake
and single original-start replay allowances. This
keeps the earlier 7112 contact and tests whether its
additional supported update can coexist with the
best known source timing.

## Results

Of 110 shore jumps, 13 find the first possible cap
near-pipe footing on **7074**. The selected A10 starts
on 7053 from the first E572 shore support. Its fresh
A28 on 7075 skips the Y112 ledge and reaches the tall
pipe at **X1236/Y64 on 7112**, the first possible
foot column. Nine of the 126 tall trials reach that
support date. The measured phase keeps raw 40 and
the full 132-pixel camera gap.

The 84 first or second available rehops give 24 real
shallow source feet, all on 7151. Their farthest live
position on 7150 is X1331.0. The first two jumps from
7112 do not reach the best recorded source brake.
A later 7113 tall foot supports A6 on 7115 and ties
the E572 preparation with the measured Left and Right
landing inputs.

The earlier 7112 footing remains supported through
7114 and matches the later start's horizontal motion
there. Waiting for the same A6 on 7115 reproduces the
later route's motion and actor checks through the
source. The two exact brake comparisons take 48,234
checks and reach no zero-scroll 7160 entry.

The [retained movie](candidates/direct-tall-source.fm2)
matches all 100 leading native observations in pinned
original-start FCEUX. It verifies the 7112 tall foot
and reaches X1347.125 at raw 17 on 7159 and X1348.0625
at raw 15 on 7160. Down on **7161** enters at
X1348.9375 and camera X1216 with zero saved scroll.
The destination holds 47/0 through descent and the
intended room is playable on **7236**. The two earlier
tall updates survive to the existing arrival time.
No earlier frame rule is saved.

```sh
set -o pipefail
experiment=experiments/E576-four-two-early-shore-tall-pipe
python3 -B "$experiment/shore_roll.py" --pin | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/shore_roll.py" --csv | diff -u "$experiment/results.csv" -
```

[Evidence](evidence.json) · [Near, tall, and source trials](results.csv)
