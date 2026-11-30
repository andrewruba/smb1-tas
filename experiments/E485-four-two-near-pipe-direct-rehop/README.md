# E485 · Rebound directly from the earlier 4-2 near-pipe top

R000 is the full-run reference. A correct source latch by **7160**
must retain 47/0 throughout descent, reach the World 8 pipe by 7710,
and reach playable 8-1 by 7912. Verify the calibrated displayed axe
from power-on before claiming a full-run gain.

## Starting state and hypothesis

Use the pinned [E481 movie](../E481-four-two-early-stack-source/candidates/stacked-shore-cap.fm2)
after 7055 at X1100.0625/Y176, raw 40 and camera X969. The vine has
already suppressed the X1352 plant allocation on the original run.
E481 clears the near pipe with longer A holds, then launches on the
Y112 ledge. A shorter jump could first land on the near pipe at Y128
and reach the tall pipe directly from its final grounded rows. This
may provide a different usable tall-pipe or east-brick foothold and
source approach. E136 used a direct rehop on its different gap-112
fast-floor movie. E478 relaunches from the tall pipe itself.

Check `CheckForJumping`, `JumpSwimSub`, `ScrollHandler`,
`DoFootCheck`, `DoPlayerSideCheck` and `ImpedePlayerMove` in
the byte-verified PRG0. An ordinary east or west correction loses
running speed. Recompute the favorable E450 first-stop deadline for
the exact E481 cap line, and compare with the observed contacts in this
experiment. Preserve live camera separation, not apparent ejection
distance in the same update.

## Search bounds

1. Restore the exact E481 original-start trace. Use Right+B with one
   fresh A on 7056–7059 held for 7–19 rows. Allow at most 52 histories
   and 9,000 native moves through 7089. Select up to three distinct
   raw-40 near-pipe supports with X below 1181 at Y128 and no lost
   horizontal pace through the launch. Prefer more late supported
   dates, then earliest support. Preserve stock A-release semantics.
2. From each selected support test a fresh Right+B+A launch on the
   supported dates among 7084–7088. Test A holds of 10, 12, 14, 16,
   18, 20, 22, 24, 26, 28 or 30 rows. Include the restored control.
   Allow at most 165 changed histories and 25,000 native moves
   through 7160. Track tall-pipe and east-brick support, first
   ordinary reset, actual camera-safe source X, and carry at raw 40.
   For a real camera-safe mouth, try effective Down in the measured
   state and observe the full descent. Confirm a distinct useful
   earliest contact or qualifying source from power-on in pinned
   FCEUX. Keep controller 2, movie commands and simultaneous
   directions unchanged outside the specified controller 1 edits.
3. Evaluate the favorable and geometry-aware terminal stop bounds
   using the E481 cap and loaded source tiles. Validate the limits
   on the real control trace and bound how late a realistically useful
   first reset can happen. No injected state or altered game data.

Keep bulk output under ignored `local/experiments/E485/`.

### Follow-up on the early tall footing

The direct screen exposes Y64 support at X1237.5625 on 7110, one
frame before the corresponding E478 footing. Continued Right+B
hits the tall-pipe Piranha. Take one native recipe at each of the
first two new support dates, preferring identical cap X. If the
preceding sample is supported, test a fresh Right+B+A launch one,
two or three rows after that foothold for 1–8 or 12 updates.
Allow at most 54 histories and 14,000 moves through 7160.
Preserve both earlier jumps, and check the same living, cap,
camera, source and replay gates. Prefer independently verifying
the new earliest footing continuing all the way to source support.

## Results

All 52 near-pipe histories, 44 direct launches and 54 fresh
rehops complete in 33,711 native advances. Five different near
supports permit at least one late launch, and the direct grid
tests the three selected prefixes. The strongest first support
is X1177.5625/Y128 on 7086 with uninterrupted running pace.
The earliest tall-pipe support is **7110 at X1237.5625/Y64**.
Three direct histories match it. All three then lose Mario to
the X1256 plant if the subsequent input remains Right+B.

The [pinned witness](candidates/direct-near-to-tall.fm2)
uses A17 on 7056, A14 on 7088 and A2 on 7113. The third jump
passes the plant and lands on the source top on **7151 at
X1340.0625/Y128**, at raw speed 40 with 131 camera pixels.
Original-start FCEUX matches all 63 sampled native RAM rows.
This gives the earlier tall footing and a different source
descent at full pace. The best measured camera-safe X remains
**1347.5625** at camera X1216, 7/16 pixel before the source mouth.
None of the tested tapes earns a Down replay.

At cap, X1362.5625 on 7160 supplies the horizontal starting
comparison. The favorable E450 terminal calculation leaves
any first east reset or first west reset through 7151 at most
X1347.1875. It grants a first west reset on 7152 up to
X1348.6875 before the final foot.

A first west reset from a rising side probe on 7152 can start
recovery no farther east than X1340.9375 because the X+2 side
probe is tested before X+13. Its generous X1348.0625 terminal
bound then requires an east correction on 7153. The next
side probe cannot reach solid pipe at X1342 from that position
at zero raw speed. A descending deep foot is the remaining
ordinary contact that could give the required correction. It
has Y133 or larger after passing the pipe's shallow support
band and cannot return to Y128–132 by continued descent.
Even granting a new grounded takeoff after that correction,
ordinary dry input takes at least ten updates to become
nonascending. The head-probe row above a qualifying
Y128–132 return is open, so a head bump cannot truncate that
return there. A rising stop after 7152 already fails the
position bound. Within this ordinary dry source geometry, the
relaxed late-stop position does not supply a real mouth.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E485-four-two-near-pipe-direct-rehop
python3 -B "$experiment/rehop.py" | diff -u "$experiment/evidence.json" -
```
