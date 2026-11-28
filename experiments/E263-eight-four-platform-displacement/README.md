# E263 — Measure platform carry added to Mario’s own horizontal movement

Ordinary horizontal movement uses signed raw speed in units of 1/16
pixel per update. The running cap is 40. `PositionPlayerOnHPlat`
adds the platform's integer step to world X after Mario's own movement
and stores that amount separately. Test whether those movements can
combine to exceed 2.5 pixels in a real controller replay while preserving
Mario's own speed. This branch is already later than R000's first-room
pipe on 15747. The score is actual displacement and retained support.

Use the archived E027 `carry-brake15647-h12.fm2` from
`local/experiments/E027/carry-boundary-001/candidates/`. Match its exact
15749 observed position at X1071.1875/Y176, raw speed zero, on horizontal
platform slot 4. The unchanged route shows a +1 carry on 15778–15782.
Run one changed native V2 trial with Right+B and A released on 15750–15782,
and include direct and restored controls. Keep controller 2 and all other
rows intact. Compare full X, signed raw speed, platform displacement and
support on every update. The source calculation predicts raw +25 on
15778 and a combined +2.5625-pixel move if the platform still supports
Mario. Independently verify the changed movie from power-on in pinned
FCEUX if it supplies the measured witness. Keep bulk files in
`local/experiments/E263/`.

## Verified result

The [selected controller replay](candidates/running-departure.fm2) moves
Mario more than 2.5 pixels on five consecutive updates while he remains
grounded on platform slot 4 at Y176. On 15778 it moves him from X1110.625
to X1113.1875, an exact 2.5625 pixels. Raw +25 supplies 1.5625 pixels and
the platform contributes another full pixel. The last measured update is
the fastest at 2.8125 pixels, with raw +29 plus the same one-pixel carry.
The raw speed byte stays below 40 throughout this witness.

| Frame | Mario X | Raw speed | Platform carry | Mario ΔX |
| ---: | ---: | ---: | ---: | ---: |
| 15777 | 1110.625 | 24 | 0 | 1.5 |
| 15778 | 1113.1875 | 25 | 1 | 2.5625 |
| 15779 | 1115.8125 | 26 | 1 | 2.625 |
| 15780 | 1118.5 | 27 | 1 | 2.6875 |
| 15781 | 1121.25 | 28 | 1 | 2.75 |
| 15782 | 1124.0625 | 29 | 1 | 2.8125 |

The native control matches E027's 34 after-frame snapshots, including
the exact 2 KiB root. The final native restore matches all 33 replayed
updates, and the changed power-on FCEUX replay matches all 34 native
snapshots byte for byte. For every update in both histories, the saved
carry equals the platform's integer X change, and Mario's exact world-X
change equals his raw speed divided by 16 plus that carry. The camera
finishes at 1012 on the changed line and 998 on the control.

The first qualifying movement is 31 updates after R000 has already
entered the first-room pipe. This verifies combined movement on the
platform at the observed phase. No pipe timing or run-time gain was
measured. The first native attempt stopped before any changed input
because the carry diagnostic was already true at the root. Adding the
zero-to-one condition to the diagnostic completed the comparison with
the committed inputs and horizon unchanged.

The [compact evidence](evidence.json) includes source, movie, full-RAM
and trace hashes. Run from the repository root with the archived E027
files available and fresh paths under ignored `local/experiments/E263`.

```sh
python3 -B scripts/try_inputs_v2.py \
  --config experiments/E263-eight-four-platform-displacement/replay.json \
  --movie local/experiments/E027/carry-boundary-001/candidates/carry-brake15647-h12.fm2 \
  --out local/experiments/E263/native-002
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E263/native-002/candidates/running-departure.fm2 \
  --out local/experiments/E263/fceux-running-001 --start 15749 --end 15782
python3 -B experiments/E263-eight-four-platform-displacement/measure.py \
  | diff -u experiments/E263-eight-four-platform-displacement/evidence.json -
```
