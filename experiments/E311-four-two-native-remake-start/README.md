# E311 · Transfer the strongest 4-2 clip to the native search start

E236’s public remake takes the correct World 4-2 source pipe on 7161,
the World 8 pipe on 7711 and starts playable 8-1 on 7933, tying R000’s
17,868 displayed frames. It reaches X563.5 with 132 integer camera
pixels on 6843, 5/8 pixel short of the necessary earlier source pace.
E308 could search the weaker E122 inputs in the native emulator.
The unmodified remake has an earlier title Start input that the
native emulator misses, so E300 used smaller FCEUX batches after the
deep contact. Import the remake’s 4-2 inputs after the verified R000
level start and check whether they reproduce the useful clip and warp.

## Fixed controller transfer and controls

Use the exact R000 movie through 6584, the first playable 4-2 update.
Replace controller 1 with the exact adapted E236 remake inputs for
6585–7933, from `local/experiments/E236/remake.fm2`. Preserve every
R000 controller 2 input and FM2 command. Check that both saved FCEUX
replays are in the same normal 4-2 control state on 6584 before making
the transfer. Keep R000 inputs after the copied interval. Score actual
events through 7940, including 6843 position/separation, correct
7161 source pipe, correct warp-room arrival, World 8 pipe and
playable 8-1. Time a full run only if playable 8-1 advances.

Observe one original-start FCEUX replay of the transferred movie
and one independent native control through the same checkpoints.
Verify ROM, build, movie and trace hashes. Do not assume the two
movies share enemy or input history just because their 4-2 starts
have equal timing. Require usable native and FCEUX agreement before
using a fresh adaptive root. If the transferred clip meets or beats
X563.5/132 in pinned playback, run the E308 beam from the new 6770
state, using all 16 A/B/Left/Right masks and up to 384 retained
states through 6843. Match all 74 inherited full-RAM observations
from the new FCEUX trace to the native control. This beam allows at
most 448,512 advances. Use the original Up inputs on protected rows
if present. Report the endpoint position, raw speed and camera pair.
Any passing X564.125/132 route earns a separately bounded source-pipe
continuation and original-start timing check.

Keep the published movie unchanged. Store the transferred FM2, bulk
native output and replay traces under ignored `local/experiments/E311/`.
Retain a derived input movie in the experiment only if it supplies
a useful distinct state or source-timing replay.

## Verified result

The [retained transfer](candidates/remake-from-r000.fm2) reproduces all
1,309 aligned samples for the selected movement, camera, saved scroll
and destination fields from the original remake. The original donor and
the transfer have different full RAM histories. The transfer’s native
and pinned FCEUX replays agree byte for byte across all **1,357** sampled
frames from playable 4-2 through 7940. The native restoration passes.

On 6843 Mario reaches **X563.5/Y84**, camera X431 and raw speed 40. The
correct source pipe still latches on 7161, the warp room starts on 7236,
the World 8 pipe latches on 7711, and playable 8-1 starts on 7933. This
supplies a native-compatible input movie with the strongest measured
first clip and correct warp.

The beam completes **428,064** controller advances. Fifty-five of 384
finalists reach running cap with at least 132 integer camera pixels.
The farthest of those reaches X563.5, matching the transferred control.
The fastest changed finalist reaches X604.9375 with only 112 camera
pixels. No combination qualifies for an earlier source test, and no
full-run timing was performed for this comparison. [Compact evidence](evidence.json)

```sh
python3 -B experiments/E311-four-two-native-remake-start/transfer.py prepare
QT_QPA_PLATFORM=offscreen SDL_VIDEODRIVER=dummy python3 -B \
  experiments/E105-eight-four-nearer-fish/verify.py \
  --movie local/experiments/E311/transfer.fm2 \
  --out local/experiments/E311/fceux-transfer-001 --start 6584 --end 7940
python3 -B experiments/E311-four-two-native-remake-start/transfer.py native
python3 -B experiments/E311-four-two-native-remake-start/transfer.py run
python3 -B experiments/E311-four-two-native-remake-start/transfer.py report \
  | diff -u experiments/E311-four-two-native-remake-start/evidence.json -
```
