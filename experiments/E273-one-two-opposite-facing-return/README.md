# E273 · Keep westward pace on the 1-2 middle-pipe return

R000 enters the World 4 pipe on 3766 and starts playable 4-1 on 3981.
The earlier interval requires the correct pipe by 3758, with the
right edge of the two-tile mouth at X2860.9375. E191's closest
grounded turnaround occurs on 3722 at X2939.9375/Y128 with raw −2 and
the correct warp already active. Its measured 3758 Down attempt is
X2903.3125/Y103 with raw −24. This experiment measures whether an
opposite-facing short hop can retain more westward speed and land
before the deadline. The potential local change is smaller than the gap
to the earlier World 4 mouth.

## Fixed input comparison

Use the exact E191 `closest-grounded-return.fm2` through 3722. The
original-start trace and exact full-RAM branch are pinned. In stock dry
movement, grounded Right changes facing while existing leftward speed
can survive. A fresh A with Left can then apply doubled horizontal
friction with the opposite facing retained in air. The early landing
can also restore the grounded running cap. Compare that mechanism
against the inherited return under the same camera and warp state.

From 3723 through 3757 use Left+B, except on the update before launch
use either Right+B or Left+Right+B. Launch on 3734 or 3735 and keep A
with Left+B for one or two updates. Use Down alone on 3758. These are
eight edits plus the unchanged and restoration controls. No controller
2 or command changes are permitted. Measure complete RAM through 3758,
including facing, movement, X, Y, speed, camera and effective Down.
Replay the strongest actual result from power-on in pinned FCEUX.
Only a correct earlier mouth qualifies for a separate 4-1 split and
full-run replay. Keep bulk observations in `local/experiments/E273/`.

## Verified result

All eight variants return to Y128 before effective Down on 3758.
The strongest [selected movie](candidates/short-opposite-facing-hop.fm2)
uses Right+B on 3733. Mario faces right while moving west at raw −10.
The one-update Left+B+A on 3734 retains that facing in the air.
Mario lands back on the middle pipe on 3754 at X2907.875/Y128 and
raw −24. Three grounded Left+B updates and the Down-only update
leave him at **X2901.125/Y128 and raw −27** on 3758. Camera X2816 and
warp control 4 persist. Compared with E191's measured input on 3758,
Mario is **2.1875 pixels farther west** and grounded at pipe height.

The paired Right+B and Left+Right+B preparations give the same X and
Y results for each launch and hold.

| Launch | A updates | Middle-pipe relanding | Effective Down on 3758 |
| ---: | ---: | ---: | --- |
| 3734 | 1 | 3754 | X2901.125, raw −27 |
| 3734 | 2 | 3756 | X2901.6875, raw −25 |
| 3735 | 1 | 3755 | X2901.5, raw −26 |
| 3735 | 2 | 3757 | X2902.0625, raw −22 |

The native comparison completes nine episodes and a restored control
in 4,082 updates. Every branch matches all 2 KiB at the root. The
unchanged native replay matches all 37 archived FCEUX observations,
and the final restore matches all 36 updates. Pinned FCEUX verifies
the changed movie from power-on and matches every RAM byte on all 37
observed frames. The leading Down is still **40.1875 pixels east of
the World 4 mouth**, and no variant latches. No 4-1 split or full-run
timing pass qualified. [Compact evidence](evidence.json)

```sh
mkdir -p local/experiments/E273
python3 -B experiments/E273-one-two-opposite-facing-return/replay.py config \
  > local/experiments/E273/config.json
python3 -B scripts/try_inputs_v2.py \
  --config local/experiments/E273/config.json \
  --movie experiments/E191-one-two-close-camera/candidates/closest-grounded-return.fm2 \
  --out local/experiments/E273/native-001
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy \
  python3 -B experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E273/native-001/candidates/launch3734-hold1-right.fm2 \
  --out local/experiments/E273/fceux-selected-001 --start 3722 --end 3758
python3 -B experiments/E273-one-two-opposite-facing-return/replay.py report \
  | diff -u experiments/E273-one-two-opposite-facing-return/evidence.json -
```
