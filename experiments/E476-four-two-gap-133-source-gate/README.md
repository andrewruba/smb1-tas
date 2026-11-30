# E476 · Measure the source-pipe pace from the new gap-133 release

R000 is the full-run reference. A converting route needs the source
pipe with destination 47/0 by 7160, World 8 by 7710, playable 8-1
by 7912 and an earlier calibrated displayed axe. E474 verifies a
133-pixel camera release on 6948. E468 previously carried a real
132-pixel route to the source top at X1339.4375 on 7160. Test
whether the extra camera pixel comes with enough movement pace.

## Bounds

1. Authenticate the E474 original-start gap-133 release and the
   best verified retimed bridge and shore through their exact FM2s
   and pinned FCEUX receipts. Authenticate the retained E468
   comparison and the loaded terrain/ROM. Measure held and first
   free positions, first raw 40 on the bridge, first grounded
   Y176/Y192 shore pose, and the final sample at raw 40 and gap 133.
   Record any positive X step greater than 40 sixteenths or any
   different actor or terrain displacement before that sample.
2. From each state compare the dry stock running cap of 2.5 pixels
   per update with the X1348 source foot threshold on 7160 and the
   preceding position needed for a zero-scroll Down. This is a
   favorable position bound for ordinary dry motion and the
   vertical lift. It grants immediate running cap and no braking
   loss. Use E441's earlier 132-gap screening projection of
   X1336.625 on 7152 and the best actual E468 support for comparison.
   With the ordinary camera following each whole pixel, gap 133
   keeps X1348 and X1349 camera-safe. The earliest mouth X does not
   change. Treat a lone positive saved scroll as a separate,
   previously failing entry condition.
3. Only if the observed anchor supplies enough pace or a distinct
   useful on-pace source setup, translate the measured world X of
   the E446 lift A24 and two measured pairs of E447/E460 or E468
   running takeoffs to the new cap line. Start the vine jump only
   from actual lift support near X972.75/Y153, then verify the
   X1008 coin brick clearance, the X1024 vine bump and absence of
   the X1352 source plant. If the path bypasses the vertical lift
   and the anchor is already beyond the vine, preserve that path
   and measure plant state independently. Try at most four
   coordinate-matched near/tall pairs and the inherited control
   through 7163. Use the same valid prior ground support and one
   neighboring A edge only when it differs in actual contact date.
   Include actual raw speed, shallow source footing and camera.
4. From one actual shallow Y128 state within the mouth projection,
   use the E447 or E468 exact ordinary ground recurrence to test
   at most 1.5 million brake transitions and two real Down pulses
   with zero saved scroll through 7245. A correct source on or
   before 7160 earns the World 8 and calibrated finish replay.
   Preserve controller 2, both simultaneous direction pairs and
   all FM2 commands. Use pinned power-on controls, with all bulk
   observations in ignored `local/experiments/E476/`. An anchor
   that fails the generous position bound earns no source search.

## Results

The retained E474 movie holds X813.4375 at gap 133 on 6948,
reaches X893.25 at raw 40 on 6982, and first stands on the
ordinary shore at **X998.25/Y176 on 7024**. Pinned FCEUX
observes X1048.25 on 7044 and **X1073.25/Y176/raw40/camera
X940 on 7054**. Every observed movement update from 6982
through 7054 advances the full 2.5 pixels. No sampled update
after the initial camera release exceeds the ordinary cap.

Even giving the 6948 release immediate full speed puts Mario
at X1343.4375 on 7160, 4.5625 pixels short of the pipe. From
the actual running bridge and shore, the cap projection is
**X1338.25 on 7160**, 9.75 pixels short. Before a zero-scroll
Down it is **X1335.75 on 7159**, 12.25 pixels short. These
arithmetic allowances waive actual braking loss. The earliest
straight cap arrival is 7164. The projection reaches only
X1318.25 on 7152, **18.375 pixels short** of E441's earlier
screening threshold. On 7160 it trails E468's measured gap-132
source support by **1.1875 pixels**.

Gap 133 would keep camera X1215 at integer X1348 and X1216
at X1349. Gap 132 allows only the first of those two pipe
columns behind the camera ceiling. The extra column gives
braking room after reaching the mouth. It does not reduce
the X1348 contact requirement. At the closest physical sample
to E446's vine-jump start, the new path is already airborne
at X973.25/Y137 on 7014, so the measured lift takeoff cannot
be copied directly. The report records the coordinate-matched
near and tall jump dates as conditional setups. The verified
anchor does not reach the pace gate, so no source inputs or
Down attempts were replayed.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
python3 -B experiments/E476-four-two-gap-133-source-gate/gate.py \
  | diff -u experiments/E476-four-two-gap-133-source-gate/evidence.json -
```
