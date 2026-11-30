# E526 · Test the Buzzy beneath the last 4-2 brick

Use R000 for timing and the capped gap-123 E512 line for the first
ordinary Buzzy encounter before the intended 47/0 source. Try earlier
release from a verified Y112 support to see whether a cap-speed
descending stomp can establish a different vertical phase near the
source. Use E522 as an independent faster-height and actor control.

## Bounds

- Authenticate the original-start E512 control and early Y112 tape.
  Authenticate the complete E522 tall archive. Inspect 7093–7137 for
  the loaded pipe and brick tiles, the feet, the ordinary slot 3 Buzzy
  and the bounding boxes on even game updates.
- Branch on the earliest verified capped Y112 support on 7093. Try
  fresh A on 7094 or 7095 with 5, 6, 7 or 8 held updates. Keep Right+B
  until 7137. Run eight changed histories and one warm control, with
  at most 7,550 advances. Preserve the unchanged prefix, both
  controller ports and movie commands.
- Evaluate a potential stomp only during the ordinary descending
  Buzzy encounter, using the collision boxes built before terrain.
  Look for a Buzzy state 4 and Mario Y speed -4, with maintained X
  speed 40 and the intended 47/0 route. An early new bounce would earn
  original-start replay and extension to source 7160, World 8
  transition 7710, and playable 8-1 on 7912. Preserve the closest
  available diagnostic in ignored output.

## Results

The older E512 source, capped warm control, and E522 lift graft each
reach the same four even collision updates on **7127, 7129, 7131 and
7133**. The Buzzy is ordinary slot 3, ID 2, X1300–1297 and Y184.
Its top collision edge is Y193. The three controls' lowest player
box edges are Y105, Y138 and Y133, respectively, during those
horizontal overlaps.

The stock player routine builds small Mario's box before resolving
background contact, so use the provisional lower edge Y+32 for
the enemy comparison. The Buzzy requires box overlap before the
stock stomp branch can change its state to 4 and Mario's Y speed
to −4.

For the capped X1204.0625 start, the first possible right side probe
reaches the tall pipe at X1248 on 7106. The running jump model
compares both launch dates with first A holds of 1–32 updates. All
64 arcs stay above the Y112 launch height through that probe, and
their initial head probes are clear. The lowest provisional position
on 7106 is Y86. The checked 7094 A16 control matches all 13 model Y
positions before and at that probe. For these approaches the left
side is clear on entry, and the right side would stop cap-speed Mario
at Y72 or lower on screen. A dry cap-preserving approach is
therefore above that height at the first probe.

The stock +3/+12 foot probes overlap the Y96 tall pipe on
7106–7122. At least one foot overlaps the following X1280–1311
brick on 7119–7134. The four-update overlap prevents a fall under
the following brick along this capped departure. A descended foot
on the brick's Y144 top can snap back to Y112 with a provisional
position up to Y116. A deeper hit stops rightward movement. Even
granting the deepest shallow hit on every tested Buzzy update,
Mario's lower box edge can reach at most **Y148**, 45 pixels above
the Buzzy.

Eight new tapes and one warm control used 7,533 native updates.
Both A5 histories reset at a tall-pipe foot contact, on 7106 or
7107. All six A6–A8 histories reach the tall pipe's live Piranha
on 7111 at X1249.0625, where its box spans Y86–92. The plant
sets engine 11 and raw X speed 0. The 7095 A8 diagnostic matches
all 45 samples in pinned FCEUX playback from power-on. None
reaches the ordinary Buzzy at cap or improves the 4-2 timing.

This bound covers the checked stationary terrain and early dry Y112
launch with the observed Buzzy phase. A changed actor or terrain
phase or a slower approach is outside it.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E526-four-two-buzzy-under-last-brick
python3 -B "$experiment/buzzy.py" | diff -u "$experiment/evidence.json" -
```
