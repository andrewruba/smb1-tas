# E615 · Check the live source plant against the earlier 4-2 pipe entry

R000 is the timing reference. E604 carries a real gap-133
route with the source plant active to the same 7151 motion
as E602. E608 finds an even earlier dry shore with the same
plant allocation. E428's no-vine route dies on 7155 after
the first shallow source foot. A different tall-pipe jump
could postpone that foot until the actual Down update and
skip the final plant check. The verified pipe-entry routine
sets engine 3 before the enemy contact routine, which only
checks normal engine 8 on alternating updates. Compare the
last eligible plant check before the latch, including both
feet, signed fall speed and saved integer scroll.

## Bounds

1. Authenticate the E604 no-vine native continuation with
   matching E602 source motion and the original-start E428
   diagnostic. Confirm the source plant's actor slot, game
   parity, bounding-box offsets, ordinary collision order
   and the X1348–1356 foot columns in verified PRG0. Compare
   the first live tall support on 7113 and track the active
   X1352 plant separately from the X1256 tall plant.
2. Starting from the actual 7113 support, try fresh A on
   7114–7118 for 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 29 or
   32 updates. Use Right+B underneath and afterward. Include
   one exact copy of E602's 7152–7161 button sequence on the
   plant-bearing controller movie. Allow at most 61 changed
   tapes and 11,000 native advances through 7166. Score first
   live Y128 foot, actual overlap before Down, camera, saved
   scroll, first injury and latest living high approach.
3. Using actual live plant boxes from the high approaches,
   bound the required X and provisional Y at each preceding
   eligible check for a 7160 or 7161 latch. Allow capped
   eastward motion and the maximum ordinary downward step.
   Test normal scrolling, known camera gap and both pipe
   feet, and explain any retained side stop or fresh jump
   outside the ordinary fall bound. Check the bound against
   native cases matching its actor phase. Pin one materially
   distinct, feasible approach or hazard diagnostic from
   power-on. An actual earlier mouth with zero scroll earns
   a separate Down replay through the intended room and
   World 8, playable 8-1 and calibrated displayed axe.

Preserve both controllers, opposing directions and commands.
Keep exhaustive data under ignored `local/experiments/E615/`.

### Match the entire plant-free finishing input

Run one additional native movie with E602's actual controller
1 rows from 7114 through 7161 on the no-vine route. Preserve
earlier rows, port two and commands. Compare normal movement
and ordered boxes to E602 from the same cap checkpoint through
the first difference near the plant. Allow at most 7,300 native
advances through 7166. Pin this matched approach if it isolates
the plant while retaining the earlier physical setup.

## Results

The 61 native descents took 10,452 advances. Thirty-six
jumps hit the tall-pipe plant on 7117. Thirteen approaches
landed on the Y128 source pipe on 7151 and hit its plant on
7155, including the copied brake. All twelve surviving
approaches passed below the source top and reached no entry.

The [matched-input replay](candidates/matched-source-plant.fm2)
copies the E602 finishing input from the 7113 tall footing.
Its movement matches E602 on every update from 7113 to 7154.
FCEUX verifies all 54 selected native RAM samples from
power-on. On 7155 both movies reach X1342.625/Y128 at
camera X1209. The active plant's left edge meets Mario's
right edge at camera-relative X146 and the engine switches
to death. E602 keeps raw speed 40 and enters the pipe on
7161 with zero saved scroll and destination 47/0.

All twelve live descents show the source plant stationary
with world box (1355, 150)–(1365, 156) through the deadline.
The last eligible enemy check before either latch is on
7159. With ordinary gap-133 movement, the feet must reach
the mouth column before Down to allow zero saved scroll.
The fall calculation allows up to 6 pixels in one update
and 10 pixels in two. It includes fractional carry and
all three ordinary gravity inputs.

| Proposed latch | Possible integer X on 7159 | Possible Y on 7159 | Player boxes | Plant-clear boxes |
| --- | ---: | ---: | ---: | ---: |
| 7160 | 1348–1349 | 122–132 | 22 | 0 |
| 7161 | 1345–1349 | 118–132 | 75 | 0 |

All boxes overlap at the preceding check under these
conditions. This limits a last-update Down press with the
observed active plant, ordinary descent and the gap-133
camera. Earlier changes to the plant or a different
movement state are outside the bound. The experiment
found no earlier source entry or frame-rule gain.

[Compact evidence](evidence.json) · [Native results](results.csv)

```sh
set -o pipefail
experiment=experiments/E615-four-two-live-source-plant-window
python3 -B "$experiment/plant_window.py" --play | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/plant_window.py" --csv | diff -u "$experiment/results.csv" -
```
