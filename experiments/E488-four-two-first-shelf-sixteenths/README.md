# E488 · Gain sixteenths at the first 4-2 shelf

R000 is the full-run reference. E311 exits the shared first shelf at
X563.5 with camera gap 132 and raw speed 40 on frame 6843. E318
lands on the next floor one update earlier but loses that lead. E349
uses the larger X564.125 screen needed for the next setup. E439
reaches 16 other measured first-floor states with different running
force and last-update steering. Its four continuation patterns tie
or trail E311. The experiment tests whether independently retiming
normal jumps and horizontal controls after those arrivals preserves
a small fraction through the shelf.

## Bounds

- Authenticate the original-start E311 and E318 movie traces and all
  16 E439 native observations at frame 6796. Compare the inherited
  E311 and E318 continuations against the existing static terrain
  model through 6843. Search ground movement, air movement and A
  timing from frame 6797 with E349's verified movement recurrence.
- Keep an X563.5625 or farther exit at raw speed 40 and camera gap of
  at least 132. Preserve all effective controls and camera hold state.
  Allow up to four million model advances and 300,000 retained states
  per root, for a maximum of 72 million advances. Report interrupted
  layers and count motions that change a tile or leave loaded terrain.
- Test the wider carry separately at X563.0625 and gap 133, a
  one-sixteenth gain against E286. Use the same bounds.
- Recheck distinct mutable head contact groups if the static comparison
  leaves any with enough optimistic pace. Recheck up to three actual
  leaders in pinned FCEUX from power-on. X564.125 or farther with the
  same speed and gap qualifies for a continuation test. Use actual
  destination 47/0 at 7160, World 8 at 7710 and playable 8-1 at 7912.
  Keep raw data under ignored `local/experiments/E488/`.

## Results

The E311 and E318 original-start FCEUX controls each match the
movement and camera model on all 47 updates. The same model
compares all 16 additional E439 floor phases from authenticated
nesl samples and their exported controller movies.

| 6843 position cut | Minimum gap | Model advances | Mutable head transitions | Best optimistic head exit |
| ---: | ---: | ---: | ---: | ---: |
| X563.5625 | 132 | 18,802,328 | 13,696 | X563.5 |
| X563.0625 | 133 | 22,442,016 | 6,400 | X563.0 |

All 36 comparisons finish within their bounds. No transition
leaves the modeled terrain. The last static frontier empties on
6821 in both comparisons. No row reaches either one-sixteenth
position cut with the required gap and raw speed 40.

The local game code's `BumpBlock` resets small Mario's vertical
speed. `X_Physics` caps ordinary air steering at raw 24 while
cached speed is below 25. For each possible first head contact,
the comparison grants one pixel of eastward correction on that
update. It gives six vertical pixels per remaining update to
cover integer speed and fractional carry and checks both foot
probes over the resulting reachable bands. Where those bands
exclude support, the bound charges only the prerequisite air
updates at raw 24 and grants immediate raw 40 afterward.

Original-start FCEUX independently replays three representative
contacts. Two bump the X496/Y80 brick on 6814, including the
larger E439 floor force of 140. The last-update-Right E439 root
bumps it on 6815. All three turn the metatile from `$52` into
`$23` and end their upward movement at Y77. They next find support
on 6828 or 6829 and finish the shelf at raw 38 and gap 132.

| Starting floor | Head contact | First support | 6843 X |
| --- | ---: | ---: | ---: |
| E311 inherited | 6814 | 6828 | 547.1875 |
| E439 force 140 | 6814 | 6828 | 547.1875 |
| E439 last-update Right, force 92 | 6815 | 6829 | 544.8125 |

One minimal Qt replay timed out before producing rows. The
same movie completed using the offscreen fallback. No shelf
candidate qualified for a source or next-section timing replay.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E488-four-two-first-shelf-sixteenths
mkdir -p local/experiments/E488
python3 -B "$experiment/first_shelf.py" --pin > local/experiments/E488/screen.json
python3 -B "$experiment/first_shelf.py" --pin --wide > local/experiments/E488/wide.json
python3 -B "$experiment/first_shelf.py" --report | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/first_shelf.py" --csv | diff -u "$experiment/results.csv" -
```
