# E481 · Carry the faster stacked-brick release to the 4-2 source

R000 is the full-run reference. E480 brings the E461 stacked-brick
route to dry far shore one frame earlier and gains 36/16 pixels,
with 131 camera pixels. Its frame-7004 lift support is X972.5625,
Y153, raw 40, camera X841. The E446/E447 vine-jump support at
the corresponding date is 3/16 pixel farther east. E460 takes
its plant-free tall-pipe jump on 7098 from the ordinary near top
at X1205.25. E480's cap line is X1205.0625 at the same check,
within 1/16 pixel of losing that support column. Test the actual
earlier jump and the distinct source approach fractions.

## Bounds

1. Authenticate E480's original-start FCEUX trace, including all
   overlapping native RAM observations from 7004 through 7055.
   Start after 7004 and inherit the whole E480 prefix. Test A24
   on 7005 or 7006 to pass the coin brick and bump the vine.
   Compare the E460 fast near/tall pair from 7058 and 7098,
   its tall holds 19–21, and near holds 29–31 with adjacent
   jumps on 7059 and 7099. Also try the translated E463 setup
   from 7060 and 7100, plus E463 and E447's 7061 variants with
   A on 7100 or 7101. Hold Right+B between jumps. Allow 22
   changed tapes and 12,000 native advances through 7163.
2. Record vine, plant, first near and tall launch support,
   raw speed and ground or side contact at the source. At
   X1348 or higher with camera X1216 or earlier, require
   zero scroll and actual Down through the source descent.
   If a distinct fast descending state appears from the
   7098 or 7099 launch, compare at most two states against
   the verified E460 ordered source-foot model on 7146–7160,
   allowing 6,000,000 ordered moves per state. Qualifying
   controller inputs earn up to two native Down replays.
   Confirm the best distinct fast support or correct latch
   in pinned FCEUX from power-on. A correct 47/0 source by
   7160 earns World 8 by 7710, playable 8-1 by 7912 and the
   calibrated displayed axe. Preserve both ports, opposing
   directions and FM2 commands. Keep bulk data in ignored
   local/experiments/E481.

## Results

The 22 changed tapes use 10,820 NES advances and reproduce
every overlapping control sample. The first vine jump bumps
the vine on 7027. Nine histories reach the source top at
raw 40 with the X1352 plant absent. The earliest tall jump
starts on 7098 from X1205.0625/Y112 on 7097 and first supports
at the source on 7148. At 7152 it reaches X1342.5625/Y128 at
camera X1211, with gap 131 and destination 47/0. This carries
the full 36/16-pixel E480 lead over E463 to the source approach.

The two distinct early descending roots complete 9,572,000
ordered checks. The A20 root admits a first west correction
on 7149. On the A21 root, the altered descent admits another
first correction on 7150. Both reach at most X1347.9375 on
the source top with camera X1216, still one sixteenth short
of the mouth. There are zero eligible 47/0 Down histories.

Original-start FCEUX matches all 160 samples on the retained
[cap movie](candidates/stacked-shore-cap.fm2). Its unchanged
Right+B continuation reaches camera X1217 and loads 66/8 on
7156. The selected movie verifies approach movement and
terrain, with no earlier source or next-section timing gain.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
set -o pipefail
experiment=experiments/E481-four-two-early-stack-source
export QT_QPA_PLATFORM=minimal SDL_VIDEODRIVER=dummy
python3 -B "$experiment/source.py" --ordered --pin
# After the local replay receipts exist:
python3 -B "$experiment/source.py" --ordered --pin | diff -u "$experiment/evidence.json" -
```
