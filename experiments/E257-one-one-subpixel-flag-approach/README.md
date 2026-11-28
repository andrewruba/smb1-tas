# E257 — Vary the final running position before the 1-1 flag

R000 starts playable 1-2 on 2486 and finishes on displayed frame
17,868. The earlier 1-1 ending needs the X3267 castle probe on 1413
and the timer by 1816. E235 is a quarter pixel short at that probe.
Use actual playable 1-2, the calibrated displayed axe and the ending
to verify any improvement.

## Starting state and hypothesis

E256 measured four early-stair descents and all 32 acceleration
phases per descent. Each reaches 1278 at X3149.0625 with raw and
cached speed 40, facing left and moving right. The direct Y164
grabs all keep leftward movement and reach the timer on 1818. A
brief brake followed by recovery can move the far end of the
trajectory west by one or more sixteenths while restoring raw
speed 40. Different integer probe crossings and retained X
fractions may produce an earlier or rightward flag grab.

Rebuild all 128 archived E256 preparations from the original-start
E164 movie through its original branch, then recapture 1272 and
1278 in the bounded native V2 harness. Require exact agreement at
1278 with the E256 archive. Preserve movie commands, controller 2
and both-direction inputs.

## Bounded approach and flag comparison

From each measured 1272 pose, model all combinations of Left and
Right with B held on the six updates through 1278. A remains
released. The horizontal model uses the verified dry-land airborne
friction and facing. Verify the measured Y, the live and unobstructed
movement corridor, and every inherited 1278 endpoint. Keep unique
cap-restored 1278 poses up to 1.25 pixels west of X3149.0625. Use
at most one million approach advances overall and retain at most
768 novel poses per height for native replay, with any omissions
reported. A native recheck must match the modeled pose for every
selected input. Exclude exact overlaps with E164, E248 and E256.

Apply the checked E127/E167 contact model and E235 grounded-state
treatment through 1289. Allow 24 million advances and one million
live states per height, or 96 million total across the four heights.
Retain distinct direct grabs by timing, height, fraction and movement
direction. Replay up to six distinct leading paths through frame
2520 in the native harness. Replay the best relevant path from
power-on in pinned NTSC/original-PPU FCEUX. A verified earlier 1-2
start earns a retimed full replay and comparison with the calibrated
displayed finish. Keep bulk artifacts in ignored
`local/experiments/E257/`.

## Verified result

The two capture batches reproduced all 128 archived endpoints byte for
byte. The six-update movement comparison checked 64 positions against
the loaded terrain and found 1,616 distinct approaches in 45,328 moves.
Their positions were 1–18 sixteenths west of the E256 arrival at
X3149.0625. All 1,616 poses matched native replay. Each height supplied
404 new poses, with zero archived overlaps or omissions under the replay cap.

| Arrival height | Modeled contact advances | Direct grab classes |
| ---: | ---: | ---: |
| 149 | 2,081,716 | 11 |
| 150 | 2,076,326 | 11 |
| 151 | 2,076,326 | 11 |
| 152 | 3,170,308 | 0 |

All four groups completed. The best grab in each of the first three
groups was on 1288 at X3161.3125/Y164. All direct classes retained
leftward movement direction.
Two distinct histories went through the native timing comparison. The
[direct-grab witness](candidates/leading-contact.fm2) started the castle
task on 1414 and wrote the timer on 1817, one frame earlier than E256
and tied with R000. Its X3265.625 on 1413 was 1.375 pixels short of the
X3267 probe. E235's rightward grab remains a quarter pixel short.
Playable 1-2 started on 2486. The Y152 comparison used an ordinary flag
grab and started playable 1-2 on 2507. Pinned original-start FCEUX
replayed the direct-grab witness through 2520 and matched all 17
full-RAM native samples. Full-run timing was outside the replay
horizon because the split tied.

[Compact evidence](evidence.json) · [Result rows](results.csv)

```sh
for stage in capture screen scout model timing verify; do
  python3 -B experiments/E257-one-one-subpixel-flag-approach/subpixels.py "$stage"
done
python3 -B experiments/E257-one-one-subpixel-flag-approach/subpixels.py report \
  | diff -u experiments/E257-one-one-subpixel-flag-approach/evidence.json -
```
