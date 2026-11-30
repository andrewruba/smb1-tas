# E502 · Check one-sixteenth leads from the remaining 4-2 shelf roots

R000 is the 17,868-frame timing reference. E311 and E289
reach the intended source on 7161 with their respective 132- and
133-pixel camera gaps. E289 carries the wider E286 shelf line. E491 measures all 299 updates from the
shelf to the final approach at raw 40. The fixed approach has no
lost subpixel to recover before the near and tall pipes. E306
and E424 put the ordinary 7160 zero-scroll cut at X564.125/raw
40 with at least 132 integer camera pixels on 6843.

E349 checks the E294 moving floor and eleven E316/E339 floor
phases only at that full position cut. E488 lowers the cuts by
checking one sixteenth beyond E311 and E286, and covers a different
set of measured floors. A slight change to the force or direction
on the remaining floors could leave an extra sixteenth through the
early jump and the first shelf release. Examine the actual motion,
side timer and camera together, including the first mutable head
contacts.

## Bounds

1. Authenticate the E294 and eleven E316/E339 floors on 6796.
   Reuse the E339 measured launch controls and E349's checked
   movement recurrence, including real side and head probes and
   the `ScrollHandler` ordering. Recheck the original-start E294
   control through its first changed block. Demonstrate that the
   twelve starts are distinct from E488's eighteen modeled poses.
2. Reuse E488's exact terrain and independent effective A,
   horizontal, grounded B and opposing-direction controls until
   6843. Screen X563.5625/raw 40/gap at least 132 and
   X563.0625/raw 40/gap at least 133 separately. Allow four million
   model advances and 300,000 retained poses per root and cut.
   Track unknown terrain and first mutable head branches and use
   the same favorable post-head pace calculation. Report any
   unfinished comparison or unbounded first mutable track.
3. Replay up to two new leaders, or one representative first head
   contact if no lead qualifies, from power-on in pinned FCEUX.
   If a replay reaches X564.125 with raw 40 and the needed gap,
   test the intended 47/0 latch by 7160, World 8 by 7710, playable
   8-1 on 7912 and the calibrated displayed axe. Preserve both ports
   and commands. Keep bulk output under ignored
   `local/experiments/E502/`.

## Results

The E339 launch controls match 2,400 recorded updates. The
E294 running recovery matches 28 further updates through 6824.
On 6825 the original game changes the X512/Y80 metatile from
`$52` to `$23`. Mario keeps raw 40 at X519.0, but has only 129
camera pixels. The remaining 18 updates cannot fit a side reset
and regain raw 40 at two raw units per update. Normal scrolling
preserves the gap at 129 through X564.0 on 6843.

| 6843 position cut | Minimum gap | Model advances | First mutable head transitions | Best favorable head exit |
| ---: | ---: | ---: | ---: | ---: |
| X563.5625 | 132 | 11,573,768 | 6,624 | X563.5 |
| X563.0625 | 133 | 14,145,272 | 3,232 | X563.0 |

All 24 comparisons finish with no missing terrain and no
qualification. The E294 moving floor's frontier empties on 6812.
The last other frontier empties on 6821 on both cuts. The head
bounds allow the earliest possible ground support in the sampled
tile bands and immediate raw 40 once that support is possible.

Original-start FCEUX verifies the best-bound `f32-neutral` head
contact. All 17 movement updates before the contact match the
model. The X496/Y80 brick changes from `$52` to `$23` on 6814.
Mario's rise ends at Y77 and raw speed 24. The next support is
on 6828. The route reaches X547.1875 at raw 38 and gap 132 on
6843. No source timing replay qualifies on these twelve starts.
Together with E488, the one-sixteenth comparison now covers 30
distinct measured first floors.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E502-four-two-archived-shelf-sixteenths
python3 -B "$experiment/archived_shelf.py" --pin | diff -u "$experiment/evidence.json" -
```
