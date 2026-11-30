# E542 · Change the last-brick release on the wide vine line

R000 is the timing reference. E540's verified wide-vine
movie carries raw 40 through the last brick. It lands at
X1307.0625/Y112 on 7139 and walks past the brick on 7140
at X1309.5625. The foot offsets are +3 and +12 in
`BlockBuffer_X_Adder`. On that step both feet clear the
right edge at X1312, so as little as a single different
descending update could miss the brick and retain the
falling speed. A short jump could instead land on the tall
pipe at Y64 and permit a different second jump.

`CheckForJumping` requires a fresh A edge on a grounded
update. `PlayerBGCollision` makes a true landing only
when the descending foot depth is below five. Check the
actual state, vertical speed and force in the emulator
before treating a visual contact as footing. The E540
far-jump screen used coarse A14/18/22/26/30 inputs on the
two fast launch updates. E523 varied a different origin
3 pixels farther east and E537 used a tall plant on its
earliest support. Neither fixes the release state here.

## Bounds

1. Authenticate E540's original-start FCEUX replay and
   its 7087 ground branch. Compare A1–13 and A27–38
   beginning on 7088 or 7089, with Right+B on every
   update except for the controlled A duration. Retain A30
   controls for both dates and check the actual footing
   before each launch. Compare last-brick and tall support,
   vertical release, source Piranha allocation, and the
   final X/camera, motion and grounded state on 7146.
   Maximum 50 trials and 10,500 emulated updates.
2. If a new continuously capped Y64 tall-pipe footing
   appears, select up to four distinct ground origins by
   earliest footing and takeoff. Check each root's two
   earliest fresh, actual supported launch updates and
   A1–8 with Right+B. Use at most 64 trials and 11,000
   emulated updates to 7146. Compare the whole inherited
   controller prefix and support row. Report any real
   change at E540's source-approach pace.
3. At the earliest E540 last-brick support, compare one
   update of Left+B or Left+Right+B with the running line,
   then return to Right+B. This tests whether the immediate
   shorter step retains a real additional grounded update.
   It uses at most two additional tapes and 7,400 advances,
   ending on 7146. If Left+B alone leaves the brick and
   Left+Right+B reaches the extra supported row, test
   two to five consecutive Left+B updates ending on 7140.
   This follow-up checks whether retaining the extra row
   needs only the 10/16-pixel westward difference to
   X1308.9375. Set a limit of four tapes and 7,500 advances.
   An original-start FCEUX replay may pin each of up to
   two distinct full-pace direct approach states, plus the
   fastest true extra brick footing if it recovers raw 40
   and comes within a pixel of E540 on 7146.
   Terminal camera steering and Down entry are outside
   this experiment. Preserve both ports, FM2 commands and
   opposing directions, and retain bulk evidence in ignored
   `local/experiments/E542/`.

## Results

The 50 direct tapes give 23 continuously capped approaches
and six changed falling states on 7146. They keep
X1324.5625, camera X1193, and raw 40. Each skips the stock
last-brick footing. The shallow pair arrives at Y123–124
with vertical speed 4 and state 2. The other four arrive
at Y133, 136, 137 or 139 with vertical speed 4 and state 1.
No X1352 plant appears in these traces.

A28 on 7088 lands on the far end of the tall pipe at
X1272.0625/Y64 on 7125 and stays grounded through 7126.
A29 on that date first lands on 7126 and walks off the next
update. It reaches Y112 on 7143 at X1317.0625, past the last
brick. The tested A1–13 direct jumps produce no tall support.
The four selected cap footings yield 40 distinct rehop
tapes. All keep raw 40, with 13 distinct changed movement
states at Y54–69 on 7146.

One Left+B update on 7140 gives away 1/16 pixel and leaves
the same vertical release. Left+Right+B secures the extra
supported update and gives away 5.5 pixels by 7146.
Four Left+B updates on 7137–7140 get **X1308.9375/Y112**
at raw 36 on 7140, the last sixteenth that leaves the +3
foot on the brick. Right+B recovers raw 40 by 7146 at
**X1323.75/Y118**, camera **X1192**. It retains the extra
grounded update for a cost of **13/16 pixel** by that date,
4.6875 pixels less than the opposing-direction input. The
player-camera gap remains 131. Five consecutive Left+B
updates also retain the extra footing and arrive 1/2 pixel
farther west on 7146.

[Shallow A29](candidates/j7088-a29.fm2), [deep A32](candidates/j7089-a32.fm2),
and the [four-update brake](candidates/left-4-ending-7140.fm2)
each match all 60 native RAM samples in the pinned
original-start FCEUX replays. The four native comparisons complete
34,484 NES advances and match the E540 control. This experiment
ends on 7146 and establishes no earlier scored split.

```sh
experiment=experiments/E542-four-two-wide-brick-release
set -o pipefail
python3 -B "$experiment/release.py" | diff -u "$experiment/evidence.json" -
python3 -B "$experiment/release.py" --csv | diff -u "$experiment/results.csv" -
```

[Compact evidence](evidence.json) · [Result rows](results.csv)
