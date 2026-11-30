# E547 · Test the last brick on E541's faster wide approach

R000 is the scoring reference. E541 carries a 10/16-pixel
lead over E540 at gap 131. It grounds on the last brick
at X1307.6875/Y112 on 7139 and steps to X1310.1875 on
7140. The +3 left foot leaves the brick when integer X
reaches 1309. E542 retained one more update at
X1308.9375 on its slower parent. The faster line needs
20/16 of earlier displacement reduction to reach that
same footing. A different tall jump could instead shift
the source-pipe contact while preserving the running lead.
In E541's recorded A29 comparison the first correction
is at the source pipe on 7149, after the tall pipe.

`CheckForJumping` needs a fresh A and actual support.
`LandPlyr` only snaps a descending foot whose overlap
depth is below five. `ScrollHandler` runs before terrain
correction. Compare measured world X, camera and side
timer, since the camera can be farther west after a
slower step without increasing player-camera separation.

## Bounds

1. Authenticate E541's original-start carry and stock
   local disassembly. Starting after 7087, try fresh A15–38
   on 7088 or 7089 while holding Right+B otherwise. Verify
   support and A receipt. Include the two E541 controls on
   7088 and compare full observations through 7160.
   Use at most 48 tapes and 11,000 native updates. Measure
   exact tall and final-brick support, approach phase on
   7146, first ordinary side correction, any increase in
   camera gap, and the last camera-safe shallow source.
2. From up to three direct schedules with distinct
   cap-paced Y112 brick support, compare Left+B for three
   to eight updates ending on 7140 and one Left+Right+B
   control on 7140. For any actual grounded update in
   7138–7140 on a chosen direct run or the quickest brake
   from that run, also compare fresh A1/A2 on the following
   update with immediate Right+B return. Limit to 48
   combined tapes and 18,000 native updates across the
   brake and rehop comparisons. Verify the inherited
   trace until the edited input.
   If the six- and seven-update Left+B schedules retain
   the extra support and bracket the last safe source
   position, replace one action in the seven-update
   brake, or add one changed action on 7141–7143 after
   the six-update brake. Try the seven alternative
   horizontal/B masks independently on each eligible
   frame, including simultaneous directions. Use at
   most 70 tapes and 12,500 advances. Keep the A and
   ordinary Right+B continuation fixed.
3. Apply E545's generous ordered source model to useful
   distinct new dry states after 7146 at verified gap
   131 or wider, with enough raw-speed pace to reach
   X1348 by 7160. Compare the matched E541 line alongside
   them. Allow 18 million movements. A useful measured
   physical state earns one original-start replay, and
   a favorable source from this local comparison earns
   a gameplay Down test. Only 47/0 through intended
   descent and the earlier verified next split can score.

Preserve both FM2 ports, original commands and both
simultaneous directions. Keep bulk trials in ignored
`local/experiments/E547/`.

## Results

The 48 direct tapes produce 23 cap approaches on 7146.
A28 and A29 both reach real Y64 support on the far end
of the tall pipe. Every one of the 20 shifted cap descents
runs into the source pipe on 7149 at ordinary Right+B.
The three cap descents with the stock 7139 brick
footing share its straight source result.

The 21 brake tapes and 18 last-brick rehops use those
three distinct supported states. Six consecutive Left+B
updates first retain 7140 footing and recover raw 40,
at X1323.25/Y118 on 7146. Seven retain the footing and
reach X1347.5625 at camera X1216 on 7156. Eight cause an
actual first source correction on 7151. Left+Right+B
takes until 7155 to correct and approaches at raw 24
on 7146. The A1/A2 rehops are at Y84–88
on 7146 and get no camera hold by 7160.

The 70 single-update variations produce 62 actual extra
brick footings and improve the best shallow step by
**6/16 pixel**. The selected [power-on movie](candidates/left7-f7139-p4.fm2)
holds Left+B on 7134–7138, B-only on 7139, and Left+B
on 7140. It keeps true support at X1308.5625/Y112 on
7140, reaches X1322.9375/Y118 at raw 40 on 7146 and
gets **X1347.9375/Y128 at camera X1216 on 7156**. Its
camera gap remains 131. This is 4/16 pixel farther than
E541's straight last-safe foot and one update earlier
than E537 reached the same last sixteenth. FCEUX from
power-on matches all 74 measured RAM observations.

The 157 native tapes use 40,393 emulated updates. No trial
widens the eligible camera gap. The ordered comparison admits 54 distinct
measured starts and completes 6,092,275 movement checks.
It allows first westward corrections as late as 7154.
Its farthest shallow foot is still X1347.9375 at camera
X1216 on 7156. Reaching the mouth at this camera position
still requires one more sixteenth. No earlier scored split
was established.

```sh
set -o pipefail
experiment=experiments/E547-four-two-faster-brick-release
python3 -B "$experiment/brick.py" --screen --pin left7-f7139-p4 | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/brick.py" --csv | diff -u "$experiment/results.csv" -
```

[Evidence](evidence.json) · [Result rows](results.csv)
