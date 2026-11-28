# E251 — Transfer the two no-Left+Right openings of 8-4

R000 starts playable 8-4 on 15223, enters the first pipe on 15747,
and reaches playable room two on 15917. Look for a correct first-pipe
entry on 15746 or an earlier correct room-two start. Follow any earlier
arrival through the displayed axe before changing the benchmark.

## Saved observations and hypothesis

The E125 staircase model excludes an earlier ordinary pipe position
from the sampled R000 entrance. E076 and E027 also bound a gain from
the moving platform's eastward phase. The four-page maze loop subtracts
1024 pixels from the camera and player, and the block buffer repeats
every 512 pixels. Thus the world X1300 threshold before the loop and
X276 afterward refer to the same two foot tiles. E238's earlier X816
pipe returns to room one.

In the public [#6456 submission](https://tasvideos.org/6456S),
zdoroviy_antony describes a distinct opening acceleration sequence and
a first-room time one frame behind R000. E063 archived a different
Maru no-Left+Right movie with the same reported total. Measure the
actual timing, then check whether either route carries a different
early or late movement state that R000 can use. The near-term test is
the actual room transition, including its duration. The movements and
loading state must be measured separately.

## Fixed original-start and transfer comparisons

Use the untouched original controller-1 rows from #6456 (the exact
public archive), the E063 Maru donor, and R000. The shared E182 adapter
fills only the empty second-controller column with neutral. Verify
the source hashes and measure both donors through the calibrated axe
and ending with the pinned NTSC/original-PPU FCEUX setup. Record the
4-2 warp, 8-4 entrance, correct first pipe and first room-two control.

Branch after R000 row 15223. Align each donor by its measured playable
8-4 start. Test the original whole first-room input, and swaps between
the donor and R000 at elapsed 4, 8, 16, 24, 32, 40, 52, 80, and 180.
Test both directions of each swap. The donor range ends at its first
correct pipe latch. Deduplicate identical policies and preserve all
original R000 commands and controller-2 rows. Use the bounded V2
harness, at most 38 changed entries plus the baseline and restore
controls, through frame 15935. Capture the staircase, maze and loading
checkpoints. Replay the leading changed transfer in pinned FCEUX
from power-on. Retiming from an earlier room-two start would require a
full original-start replay to the calibrated axe. Large traces and
unselected movies stay under `local/experiments/E251/`.

## Independent pipe input

The fixed transfers inherited each donor's Down timing or R000's later
Down row. Repeat the distinct changed paths with one early Down request
on either 15746 or 15747. Independently test Down alone and Right+B+Down
because the latter loses Down on grounded updates but retains it in
air. Include the same four variants on unmodified R000. Keep other
rows as captured through the original transfer. The second batch is
bounded to 156 changed episodes plus direct and restored controls and
the same horizon. This distinguishes a late recorded button press from
an actual position or height shortfall.
