# E259 — Change the right-facing descent height into the 1-1 flag base

R000 starts playable 1-2 on 2486 and finishes at the displayed axe on
17,868. E235 and E258 miss the earlier X3267 castle trigger on 1413 by
one quarter pixel. On that path the timer needs to start by 1816 for a
possible playable 1-2 on 2465. Measure the actual split and verify any
earlier route to the original-start displayed axe and ending.

## Starting state and hypothesis

Rebuild the E258 preparation from the pinned E090 faster surface movie.
On frame 1217, E258 reaches X2996.5625/Y48 with raw and cached speed 40
and rightward facing. The selected Y149 descent stops at X3157.4375/Y165
on 1282. Its later footing corrections and fresh jump retain a 7/16-pixel
fraction at the flag. In the verified disassembly, `DoFootCheck` lands
Mario for a corresponding Y nibble below five and applies a horizontal
correction at deeper overlap. A slightly higher descent changes the
frame on which each branch can occur. That may permit a different
foot or shaft contact before the timer deadline.

Keep the first two jumps of E258. On the upper stair compare four
final jumps from the source calculation. The pairs are the first A
press and the number of consecutive updates held.

| Target Y on 1278 | First A | Hold |
| ---: | ---: | ---: |
| 145 | 1218 | 12 |
| 146 | 1219 | 11 |
| 147 | 1223 | 8 |
| 148 | 1224 | 7 |

## Bounded comparison

1. Branch after 1172 in the native V2 harness, with the exact E090
   parent and the E258 preparations as controls. For each final jump
   keep Right+B outside the coasts. Remove Right from the first 0–63
   updates of 1200–1216 followed by the updates after the final launch
   through 1272. Preserve A and B. Record the actual 1217 setup and
   the 1272 and 1278 states of the 256 changed histories. Verify that
   the six late updates start above clear terrain at the predicted
   height, vertical speed and running pace before modeling alternatives.
2. From 1272 model all four horizontal masks per update through 1278,
   holding B and releasing A. Keep the verified old rightward speed-40
   endpoints as arithmetic controls. Retain distinct right-facing
   terminal poses from X3148.0 through X3149.0625 at raw and cached
   speeds 38–40. Allow a total of one million corridor advances. Exclude
   exact overlaps with the existing E164/E208/E248/E256–E258 archives.
   Replay up to 768 roots per height in the native harness. If needed,
   distribute the cap across both X position and retained speed and
   report every omission. Require exact model agreement on each retained
   live pose before the contact screen.
3. Use the E127/E167 contact model and E235 grounded reduction through
   1289. Bound each height to 24 million advances and one million live
   poses. Replay up to six distinct leaders or controls through 2520
   and measure flag contact, castle task, timer and playable 1-2. Verify
   the leading path from the original start in pinned FCEUX. If an earlier
   split qualifies, retime and replay the inherited suffix and check the
   displayed axe and ending with the E001 calibration.

Keep simultaneous directions and unchanged controller 2 and command
rows. Keep bulk traces and trial movies under `local/experiments/E259/`.

## Follow-up scope for the omitted poses

The native cap selected 768 of 2,044 eligible poses per height. The
contact model found zero direct classes from those 3,072 verified poses.
Apply the same contact model, pruning and 1289 horizon to the other
1,276 exact corridor endpoints per height. Use the measured preparation
states and the already checked collision-free six-update recurrence.
These extra endpoints are modeled. Bound the additional comparison to
24 million contact advances and one million live poses per height.
Any direct class that advances the modeled timing or changes the grab
height earns a native root and timing replay followed by the same pinned
verification. If no such class appears, retain the model coverage with
the original native timing evidence.

## Verified result

All 256 preparations reach the intended heights, and both E258 restoration
controls match their full-RAM snapshots. The corridor recurrence reproduces
the straight arrivals and retains 2,044 distinct approaches per height.
All 3,072 selected poses match native replay, including raw speeds 38 and
39. The remaining 5,104 endpoints were evaluated by the model. Both passes
complete through 1289, totaling 1,176,624 contact advances. No group yields
a direct grab within that scope.

The four selected timing movies each begin playable 1-2 on 2507, one
21-frame interval after R000. In the pinned [Y145 replay](candidates/leading-contact.fm2),
Mario is at X3156.5625/Y157 on 1281 and attaches at X3161.0625/Y160 on
1282. The engine enters the ordinary flag-lowering routine and reaches
engine 5 on 1344. The timer is written on 1850. Pinned FCEUX matches
20 full-RAM native samples through 2520. The different descent changes
the base contact, and this timing path still loses the interval. The
full-run timing benchmark remains R000 at 17,868 displayed frames.

[Compact evidence](evidence.json) · [Result row](results.csv)

```sh
for stage in check phases screen scout model omitted timing verify; do
  python3 -B experiments/E259-one-one-higher-right-facing-descents/descents.py "$stage"
done
python3 -B experiments/E259-one-one-higher-right-facing-descents/descents.py report \
  | diff -u experiments/E259-one-one-higher-right-facing-descents/evidence.json -
```
